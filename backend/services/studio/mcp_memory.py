"""
MCP Memory Service
Manages agent execution memories for cross-session learning.
Tracks successful patterns, failed attempts, and performance metrics.

Features:
- Store execution memories with context
- Retrieve relevant memories for new agent creation
- Learn from successful/failed patterns
- Track performance improvements over time
- Memory pruning and optimization
"""

import logging
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime, timedelta
from sqlalchemy import select, and_, desc
from sqlalchemy.ext.asyncio import AsyncSession

from backend.models import AgentExecution, Agent, ExecutionStatus
from backend.services.studio.mcp_storage import mcp_storage_service

logger = logging.getLogger(__name__)


class MCPMemoryService:
    """
    Service for managing agent execution memories.
    Integrates with MCP storage for persistent memory and learning.
    """

    @staticmethod
    async def store_execution_memory(
        db: AsyncSession,
        agent_id: str,
        execution_id: str,
        workspace_id: str,
        intent: str,
        sql_query: str,
        success: bool,
        execution_time_ms: int,
        token_usage: int,
        error_message: Optional[str] = None
    ) -> str:
        """
        Store execution memory for learning.

        Args:
            db: Database session
            agent_id: Agent UUID
            execution_id: Execution UUID
            workspace_id: workspace UUID
            intent: Natural language intent
            sql_query: Generated SQL query
            success: Whether execution succeeded
            execution_time_ms: Execution duration
            token_usage: LLM tokens consumed
            error_message: Error message if failed

        Returns:
            Memory ID
        """
        try:
            metadata = {
                "execution_time_ms": execution_time_ms,
                "token_usage": token_usage,
                "error_message": error_message,
                "timestamp": datetime.utcnow().isoformat()
            }

            # Store in MCP
            memory_id = await mcp_storage_service.store_agent_memory(
                agent_id=agent_id,
                execution_id=execution_id,
                intent=intent,
                sql_query=sql_query,
                success=success,
                metadata=metadata
            )

            # Update agent's MCP memory ID in database
            if memory_id and success:
                result = await db.execute(
                    select(Agent).where(Agent.id == agent_id)
                )
                agent = result.scalar_one_or_none()
                if agent and not agent.mcp_memory_id:
                    agent.mcp_memory_id = memory_id
                    await db.commit()

            logger.info(f"Stored execution memory: {memory_id}")
            return memory_id

        except Exception as e:
            logger.error(f"Failed to store execution memory: {e}")
            return ""

    @staticmethod
    async def retrieve_relevant_memories(
        db: AsyncSession,
        agent_id: str,
        intent: str,
        limit: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Retrieve relevant memories for similar intents.

        Args:
            db: Database session
            agent_id: Agent UUID
            intent: Current intent to match against
            limit: Maximum memories to return

        Returns:
            List of relevant memories
        """
        try:
            # Get memories from MCP storage
            memories = await mcp_storage_service.retrieve_agent_memories(
                agent_id=agent_id,
                limit=limit * 2,  # Get more to filter
                success_only=True
            )

            # Simple keyword-based relevance scoring
            scored_memories = []
            intent_keywords = set(intent.lower().split())

            for memory in memories:
                memory_intent = memory.get('intent', '').lower()
                memory_keywords = set(memory_intent.split())

                # Calculate keyword overlap
                overlap = len(intent_keywords & memory_keywords)
                relevance_score = overlap / max(len(intent_keywords), 1)

                if relevance_score > 0.1:  # Minimum relevance threshold
                    scored_memories.append({
                        **memory,
                        'relevance_score': relevance_score
                    })

            # Sort by relevance and return top results
            scored_memories.sort(key=lambda m: m['relevance_score'], reverse=True)
            return scored_memories[:limit]

        except Exception as e:
            logger.error(f"Failed to retrieve relevant memories: {e}")
            return []

    @staticmethod
    async def get_agent_performance_metrics(
        db: AsyncSession,
        agent_id: str,
        days: int = 30
    ) -> Dict[str, Any]:
        """
        Calculate agent performance metrics over time.

        Args:
            db: Database session
            agent_id: Agent UUID
            days: Number of days to analyze

        Returns:
            Performance metrics dict
        """
        try:
            since = datetime.utcnow() - timedelta(days=days)

            # Query executions
            result = await db.execute(
                select(AgentExecution)
                .where(
                    and_(
                        AgentExecution.agent_id == agent_id,
                        AgentExecution.created_at >= since
                    )
                )
                .order_by(desc(AgentExecution.created_at))
            )
            executions = result.scalars().all()

            if not executions:
                return {
                    "total_executions": 0,
                    "success_rate": 0.0,
                    "avg_execution_time_ms": 0,
                    "avg_token_usage": 0,
                    "improvement_trend": "insufficient_data"
                }

            # Calculate metrics
            total = len(executions)
            successful = sum(1 for e in executions if e.status == ExecutionStatus.completed)
            failed = total - successful

            success_rate = (successful / total) * 100 if total > 0 else 0

            avg_time = sum(e.execution_time_ms or 0 for e in executions) / total
            avg_tokens = sum(e.token_usage or 0 for e in executions) / total

            # Calculate improvement trend (compare first half vs second half)
            mid_point = len(executions) // 2
            if mid_point > 0:
                recent_success = sum(
                    1 for e in executions[:mid_point]
                    if e.status == ExecutionStatus.completed
                )
                older_success = sum(
                    1 for e in executions[mid_point:]
                    if e.status == ExecutionStatus.completed
                )

                recent_rate = (recent_success / mid_point) * 100
                older_rate = (older_success / (total - mid_point)) * 100

                if recent_rate > older_rate + 5:
                    trend = "improving"
                elif recent_rate < older_rate - 5:
                    trend = "declining"
                else:
                    trend = "stable"
            else:
                trend = "insufficient_data"

            return {
                "total_executions": total,
                "successful_executions": successful,
                "failed_executions": failed,
                "success_rate": round(success_rate, 2),
                "avg_execution_time_ms": round(avg_time, 2),
                "avg_token_usage": round(avg_tokens, 2),
                "improvement_trend": trend,
                "period_days": days
            }

        except Exception as e:
            logger.error(f"Failed to calculate performance metrics: {e}")
            return {"error": str(e)}

    @staticmethod
    async def get_common_error_patterns(
        db: AsyncSession,
        agent_id: str,
        limit: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Identify common error patterns for an agent.

        Args:
            db: Database session
            agent_id: Agent UUID
            limit: Maximum error patterns to return

        Returns:
            List of error patterns with frequency
        """
        try:
            # Query failed executions
            result = await db.execute(
                select(AgentExecution)
                .where(
                    and_(
                        AgentExecution.agent_id == agent_id,
                        AgentExecution.status == ExecutionStatus.failed
                    )
                )
                .order_by(desc(AgentExecution.created_at))
                .limit(100)  # Analyze recent 100 failures
            )
            failed_executions = result.scalars().all()

            if not failed_executions:
                return []

            # Group by error type
            error_counts: Dict[str, int] = {}
            error_examples: Dict[str, str] = {}

            for execution in failed_executions:
                error_msg = execution.error_message or "Unknown error"

                # Categorize error
                if "timeout" in error_msg.lower():
                    error_type = "Query Timeout"
                elif "syntax" in error_msg.lower():
                    error_type = "SQL Syntax Error"
                elif "permission" in error_msg.lower() or "access" in error_msg.lower():
                    error_type = "Permission Denied"
                elif "not found" in error_msg.lower() or "does not exist" in error_msg.lower():
                    error_type = "Table/Column Not Found"
                elif "connection" in error_msg.lower():
                    error_type = "Database Connection Error"
                else:
                    error_type = "Other Error"

                error_counts[error_type] = error_counts.get(error_type, 0) + 1
                if error_type not in error_examples:
                    error_examples[error_type] = error_msg[:200]  # Store example

            # Sort by frequency
            error_patterns = [
                {
                    "error_type": error_type,
                    "count": count,
                    "percentage": round((count / len(failed_executions)) * 100, 2),
                    "example": error_examples[error_type]
                }
                for error_type, count in sorted(
                    error_counts.items(),
                    key=lambda x: x[1],
                    reverse=True
                )
            ]

            return error_patterns[:limit]

        except Exception as e:
            logger.error(f"Failed to get error patterns: {e}")
            return []

    @staticmethod
    async def prune_old_memories(
        db: AsyncSession,
        agent_id: str,
        keep_days: int = 90
    ) -> int:
        """
        Prune old execution memories to save storage.

        Args:
            db: Database session
            agent_id: Agent UUID
            keep_days: Number of days to retain

        Returns:
            Number of memories pruned
        """
        try:
            cutoff_date = datetime.utcnow() - timedelta(days=keep_days)

            # This would require implementation in MCP storage
            # For now, just log the intent
            logger.info(f"Memory pruning for agent {agent_id} (keep {keep_days} days)")

            # Future: Implement actual pruning in mcp_storage
            # pruned_count = await mcp_storage.prune_memories(agent_id, cutoff_date)

            return 0  # Placeholder

        except Exception as e:
            logger.error(f"Failed to prune memories: {e}")
            return 0

    @staticmethod
    async def get_learning_insights(
        db: AsyncSession,
        agent_id: str
    ) -> Dict[str, Any]:
        """
        Generate learning insights for an agent.

        Args:
            db: Database session
            agent_id: Agent UUID

        Returns:
            Learning insights dict
        """
        try:
            # Get performance metrics
            metrics = await MCPMemoryService.get_agent_performance_metrics(
                db, agent_id, days=30
            )

            # Get error patterns
            errors = await MCPMemoryService.get_common_error_patterns(
                db, agent_id, limit=3
            )

            # Get memory count
            memories = await mcp_storage_service.retrieve_agent_memories(
                agent_id=agent_id,
                limit=1000,
                success_only=False
            )

            insights = {
                "agent_id": agent_id,
                "performance": metrics,
                "top_errors": errors,
                "total_memories": len(memories),
                "successful_memories": sum(1 for m in memories if m.get('success')),
                "learning_enabled": mcp_storage_service.enabled,
                "recommendations": []
            }

            # Generate recommendations
            if metrics.get('success_rate', 0) < 70:
                insights['recommendations'].append({
                    "type": "low_success_rate",
                    "message": "Success rate is below 70%. Consider reviewing common errors and improving query generation."
                })

            if errors and len(errors) > 0:
                top_error = errors[0]
                insights['recommendations'].append({
                    "type": "frequent_error",
                    "message": f"Most frequent error: {top_error['error_type']} ({top_error['percentage']}% of failures)"
                })

            if metrics.get('improvement_trend') == 'declining':
                insights['recommendations'].append({
                    "type": "declining_performance",
                    "message": "Agent performance is declining. Consider retraining or schema updates."
                })

            return insights

        except Exception as e:
            logger.error(f"Failed to generate learning insights: {e}")
            return {"error": str(e)}

    @staticmethod
    async def store_agent_creation_memory(
        db: AsyncSession,
        agent_id: str,
        workspace_id: str,
        user_input: str,
        agent_type: str,
        workflow_definition: Dict[str, Any],
        success: bool,
        metadata: Dict[str, Any] = None
    ) -> str:
        """
        Store agent creation memory for learning from successful agent creation patterns.

        Args:
            db: Database session
            agent_id: Agent UUID
            workspace_id: Workspace UUID
            user_input: Original user request
            agent_type: Type of agent ('report', 'analysis', 'domain')
            workflow_definition: Complete workflow definition
            success: Whether agent creation was successful
            metadata: Additional metadata

        Returns:
            Workflow ID
        """
        try:
            workflow_id = await mcp_storage_service.store_agent_workflow(
                agent_id=agent_id,
                workspace_id=workspace_id,
                user_input=user_input,
                agent_type=agent_type,
                workflow_definition=workflow_definition,
                success=success,
                metadata=metadata or {}
            )

            logger.info(f"Stored agent creation memory: {workflow_id}")
            return workflow_id

        except Exception as e:
            logger.error(f"Failed to store agent creation memory: {e}")
            return ""

    @staticmethod
    async def retrieve_similar_agent_workflows(
        db: AsyncSession,
        user_input: str,
        agent_type: str,
        workspace_id: str,
        threshold: float = 0.7,
        limit: int = 5
    ) -> List[Tuple[Dict[str, Any], float]]:
        """
        Retrieve similar agent workflows based on user input similarity.

        Args:
            db: Database session
            user_input: Current user request
            agent_type: Type of agent being created
            workspace_id: Current workspace
            threshold: Minimum similarity score
            limit: Maximum results to return

        Returns:
            List of (workflow_data, similarity_score) tuples
        """
        try:
            similar_workflows = await mcp_storage_service.find_similar_agent_workflows(
                user_input=user_input,
                agent_type=agent_type,
                workspace_id=workspace_id,
                threshold=threshold,
                limit=limit
            )

            return similar_workflows

        except Exception as e:
            logger.error(f"Failed to retrieve similar agent workflows: {e}")
            return []

    @staticmethod
    async def store_visualization_pattern_memory(
        db: AsyncSession,
        agent_id: str,
        workspace_id: str,
        agent_type: str,
        data_structure: Dict[str, Any],
        recommended_chart: str,
        success_metric: float,
        metadata: Dict[str, Any] = None
    ) -> str:
        """
        Store visualization pattern for learning from successful visualization recommendations.

        Args:
            db: Database session
            agent_id: Agent UUID
            workspace_id: Workspace UUID
            agent_type: Type of agent
            data_structure: Structure of the data being visualized
            recommended_chart: Chart type that worked well
            success_metric: Success score for this visualization
            metadata: Additional metadata

        Returns:
            Pattern ID
        """
        try:
            pattern_id = await mcp_storage_service.store_visualization_pattern(
                agent_id=agent_id,
                workspace_id=workspace_id,
                agent_type=agent_type,
                data_structure=data_structure,
                recommended_chart=recommended_chart,
                success_metric=success_metric,
                metadata=metadata or {}
            )

            logger.info(f"Stored visualization pattern memory: {pattern_id}")
            return pattern_id

        except Exception as e:
            logger.error(f"Failed to store visualization pattern memory: {e}")
            return ""

    @staticmethod
    async def retrieve_visualization_recommendations(
        db: AsyncSession,
        agent_type: str,
        workspace_id: str,
        data_structure: Dict[str, Any],
        limit: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Retrieve visualization recommendations based on similar data structures.

        Args:
            db: Database session
            agent_type: Type of agent
            workspace_id: Current workspace
            data_structure: Structure of the data to visualize
            limit: Maximum recommendations to return

        Returns:
            List of visualization pattern dicts
        """
        try:
            patterns = await mcp_storage_service.retrieve_visualization_patterns(
                agent_type=agent_type,
                workspace_id=workspace_id,
                data_structure_hint=data_structure,
                limit=limit
            )

            return patterns

        except Exception as e:
            logger.error(f"Failed to retrieve visualization recommendations: {e}")
            return []

    @staticmethod
    async def store_cross_agent_learning_pattern(
        db: AsyncSession,
        source_agent_type: str,
        target_agent_type: str,
        similarity_context: Dict[str, Any],
        successful_adaptation: bool,
        metadata: Dict[str, Any] = None
    ) -> str:
        """
        Store patterns of successful adaptations between agent types for cross-agent learning.

        Args:
            db: Database session
            source_agent_type: Original agent type
            target_agent_type: Target agent type
            similarity_context: Context showing why adaptation was made
            successful_adaptation: Whether the adaptation worked
            metadata: Additional metadata

        Returns:
            Pattern ID
        """
        try:
            pattern_id = await mcp_storage_service.store_cross_agent_pattern(
                source_agent_type=source_agent_type,
                target_agent_type=target_agent_type,
                similarity_context=similarity_context,
                successful_adaptation=successful_adaptation,
                metadata=metadata or {}
            )

            logger.info(f"Stored cross-agent learning pattern: {pattern_id}")
            return pattern_id

        except Exception as e:
            logger.error(f"Failed to store cross-agent learning pattern: {e}")
            return ""

    @staticmethod
    async def retrieve_cross_agent_patterns(
        db: AsyncSession,
        source_agent_type: str = None,
        target_agent_type: str = None,
        limit: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Retrieve cross-agent learning patterns.

        Args:
            db: Database session
            source_agent_type: Filter by source agent type
            target_agent_type: Filter by target agent type
            limit: Maximum patterns to return

        Returns:
            List of cross-agent pattern dicts
        """
        try:
            patterns = await mcp_storage_service.retrieve_cross_agent_patterns(
                source_agent_type=source_agent_type,
                target_agent_type=target_agent_type,
                limit=limit
            )

            return patterns

        except Exception as e:
            logger.error(f"Failed to retrieve cross-agent patterns: {e}")
            return []


# Global instance
mcp_memory_service = MCPMemoryService()
