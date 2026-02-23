"""
Execution Worker
Handles async execution of agent workflows in the background.

Features:
- Async agent execution using job queue
- Status updates in real-time
- Result persistence to database
- Error handling and logging
"""

import logging
import uuid as uuid_module
from typing import Dict, Any, Optional
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from backend.database import get_db, set_workspace_context
from backend.models import AgentExecution, Agent, Workspace, ExecutionStatus
from backend.agents.base import agent_registry
from backend.services.job_queue import job_queue
from backend.services.usage_tracker import usage_tracker
from backend.services.webhook_dispatcher import webhook_dispatcher

logger = logging.getLogger(__name__)


class ExecutionWorkerService:
    """
    Worker for executing agents asynchronously.
    """

    async def execute_agent_async(
        self,
        execution_id: str,
        agent_id: str,
        workspace_id: str,
        user_id: str,
        input_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Execute an agent asynchronously.

        Args:
            execution_id: Execution record ID
            agent_id: Agent ID
            workspace_id: Workspace ID
            user_id: User ID
            input_data: Input parameters

        Returns:
            Execution result dict
        """
        async with get_db() as db:
            try:
                # Set workspace context for RLS
                await set_workspace_context(db, workspace_id)

                # Update execution status to running
                await self._update_execution_status(
                    db, execution_id, ExecutionStatus.running
                )

                # Dispatch webhook: execution.started
                await webhook_dispatcher.dispatch_event(
                    db,
                    workspace_id,
                    "execution.started",
                    {
                        "execution_id": execution_id,
                        "agent_id": agent_id,
                        "started_at": datetime.utcnow().isoformat()
                    }
                )

                # Get agent
                agent_result = await db.execute(
                    select(Agent).where(Agent.id == uuid_module.UUID(agent_id))
                )
                agent = agent_result.scalar_one_or_none()

                if not agent:
                    raise Exception(f"Agent {agent_id} not found")

                if not agent.workflow_definition:
                    raise Exception(f"Agent {agent_id} has no workflow definition")

                # Get workspace
                workspace_result = await db.execute(
                    select(Workspace).where(Workspace.id == uuid_module.UUID(workspace_id))
                )
                workspace = workspace_result.scalar_one_or_none()

                if not workspace:
                    raise Exception(f"Workspace {workspace_id} not found")

                # Execute agent workflow
                start_time = datetime.utcnow()

                # Get agent engine
                engine = agent_registry.create_instance(agent.engine_type)

                # Execute workflow
                result = await engine.execute_workflow(
                    workflow=agent.workflow_definition,
                    input_data=input_data,
                    db_config=workspace.db_config,
                    workspace_id=workspace_id
                )

                end_time = datetime.utcnow()
                duration_ms = int((end_time - start_time).total_seconds() * 1000)

                # Update execution with results
                execution_result = await db.execute(
                    select(AgentExecution).where(
                        AgentExecution.id == uuid_module.UUID(execution_id)
                    )
                )
                execution = execution_result.scalar_one()

                execution.status = ExecutionStatus.completed
                execution.result_data = result
                execution.completed_at = end_time
                execution.execution_time_ms = duration_ms

                # Track token usage if available
                if result.get("tokens_used"):
                    execution.tokens_used = result["tokens_used"]

                    # Record usage metrics
                    await usage_tracker.record_usage(
                        db,
                        workspace_id,
                        "llm_tokens",
                        result["tokens_used"]
                    )

                # Record execution metric
                await usage_tracker.record_usage(
                    db, workspace_id, "executions", 1
                )

                # Record query time metric
                await usage_tracker.record_usage(
                    db, workspace_id, "query_time_ms", duration_ms
                )

                await db.commit()
                await db.refresh(execution)

                logger.info(
                    f"Execution {execution_id} completed successfully "
                    f"(duration: {duration_ms}ms)"
                )

                # Dispatch webhook: execution.completed
                await webhook_dispatcher.dispatch_event(
                    db,
                    workspace_id,
                    "execution.completed",
                    {
                        "execution_id": execution_id,
                        "agent_id": agent_id,
                        "status": "completed",
                        "duration_ms": duration_ms,
                        "completed_at": end_time.isoformat()
                    }
                )

                return {
                    "execution_id": execution_id,
                    "status": "completed",
                    "result": result,
                    "duration_ms": duration_ms
                }

            except Exception as e:
                logger.error(f"Execution {execution_id} failed: {e}", exc_info=True)

                # Update execution with error
                try:
                    await self._update_execution_error(db, execution_id, str(e))

                    # Dispatch webhook: execution.failed
                    await webhook_dispatcher.dispatch_event(
                        db,
                        workspace_id,
                        "execution.failed",
                        {
                            "execution_id": execution_id,
                            "agent_id": agent_id,
                            "error": str(e),
                            "failed_at": datetime.utcnow().isoformat()
                        }
                    )
                except Exception as update_error:
                    logger.error(f"Failed to update execution error: {update_error}")

            return {
                "execution_id": execution_id,
                "status": "failed",
                "error": str(e)
            }

    async def _update_execution_status(
        self,
        db: AsyncSession,
        execution_id: str,
        status: ExecutionStatus
    ):
        """Update execution status."""
        result = await db.execute(
            select(AgentExecution).where(
                AgentExecution.id == uuid_module.UUID(execution_id)
            )
        )
        execution = result.scalar_one_or_none()

        if execution:
            execution.status = status

            if status == ExecutionStatus.running:
                execution.started_at = datetime.utcnow()

            await db.commit()

    async def _update_execution_error(
        self,
        db: AsyncSession,
        execution_id: str,
        error: str
    ):
        """Update execution with error."""
        result = await db.execute(
            select(AgentExecution).where(
                AgentExecution.id == uuid_module.UUID(execution_id)
            )
        )
        execution = result.scalar_one_or_none()

        if execution:
            execution.status = ExecutionStatus.failed
            execution.error_message = error
            execution.completed_at = datetime.utcnow()

            await db.commit()

    async def queue_execution(
        self,
        execution_id: str,
        agent_id: str,
        workspace_id: str,
        user_id: str,
        input_data: Dict[str, Any]
    ) -> str:
        """
        Queue an execution for async processing.

        Args:
            execution_id: Execution record ID
            agent_id: Agent ID
            workspace_id: Workspace ID
            user_id: User ID
            input_data: Input parameters

        Returns:
            Job ID
        """
        job_id = await job_queue.enqueue(
            task_func=self.execute_agent_async,
            task_kwargs={
                "execution_id": execution_id,
                "agent_id": agent_id,
                "workspace_id": workspace_id,
                "user_id": user_id,
                "input_data": input_data
            },
            job_id=execution_id,  # Use execution_id as job_id for tracking
            max_retries=2
        )

        logger.info(
            f"Queued execution {execution_id} for agent {agent_id} "
            f"(job_id: {job_id})"
        )

        return job_id

    def get_execution_status(self, execution_id: str) -> Optional[Dict[str, Any]]:
        """
        Get execution status from job queue.

        Args:
            execution_id: Execution ID

        Returns:
            Job status dict or None
        """
        return job_queue.get_job_status(execution_id)

    def cancel_execution(self, execution_id: str) -> bool:
        """
        Cancel a running execution.

        Args:
            execution_id: Execution ID

        Returns:
            True if cancelled
        """
        return job_queue.cancel_job(execution_id)


# Global instance
execution_worker_service = ExecutionWorkerService()
