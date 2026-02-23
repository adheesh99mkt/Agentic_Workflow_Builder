"""
Executions API Router
Execute agents and view execution history
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel
from typing import Optional
import uuid
from datetime import datetime

from backend.database import get_db, set_workspace_context
from backend.models import Agent, AgentExecution, ExecutionStatus, Workspace, User, AgentStatus
from backend.middleware.auth import get_current_user, TokenData
from backend.agents.base import agent_registry, AgentContext, AgentWorkflow
from backend.services.studio.mcp_memory import mcp_memory_service
import logging

logger = logging.getLogger(__name__)

executions_router = APIRouter(prefix="/executions", tags=["executions"])


class ExecutionRequest(BaseModel):
    agent_id: uuid.UUID


class ExecutionResponse(BaseModel):
    id: uuid.UUID
    agent_id: uuid.UUID
    status: ExecutionStatus
    row_count: Optional[int]
    execution_time_ms: Optional[int]
    data: Optional[dict]
    error_message: Optional[str]
    created_at: str
    completed_at: Optional[str]
    
    class Config:
        from_attributes = True


@executions_router.post("/", response_model=ExecutionResponse, status_code=status.HTTP_201_CREATED)
async def execute_agent(
    exec_request: ExecutionRequest,
    current_user: TokenData = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Execute an agent.

    Steps:
    1. Load agent + workspace (for db_config / schema_metadata)
    2. Create execution record
    3. Run agent engine with real DB credentials
    4. Store results and logs
    5. Return execution result
    """
    # Get agent
    agent_result = await db.execute(
        select(Agent).where(Agent.id == exec_request.agent_id)
    )
    agent = agent_result.scalar_one_or_none()

    if not agent:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Agent not found")

    # Verify the agent belongs to the caller's workspace
    is_platform_admin = "platform_admin" in current_user.roles
    if not is_platform_admin:
        caller_workspace_id = current_user.workspace_id
        if not caller_workspace_id:
            user_lookup = await db.execute(
                select(User).where(User.keycloak_id == current_user.user_id)
            )
            _u = user_lookup.scalar_one_or_none()
            caller_workspace_id = str(_u.workspace_id) if _u and _u.workspace_id else None
        if not caller_workspace_id or str(agent.workspace_id) != caller_workspace_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")

    if agent.status != AgentStatus.active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Agent is not active (current status: {agent.status}). Activate the agent before executing.",
        )

    # Load workspace to get db_config and schema_metadata
    workspace_result = await db.execute(
        select(Workspace).where(Workspace.id == agent.workspace_id)
    )
    workspace = workspace_result.scalar_one_or_none()
    if not workspace:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Workspace for agent not found (workspace_id={agent.workspace_id}). "
                   "Re-create the agent to associate it with your workspace.",
        )
    workspace_db_config = workspace.db_config or {}
    workspace_schema = workspace.schema_metadata or {}

    # Validate database connection BEFORE creating the execution record.
    # Decrypt the config (if encrypted) so we can check the actual fields.
    from backend.utils.db_helpers import get_decrypted_db_config
    try:
        if not workspace_db_config:
            raise ValueError(
                "No database connection configured for this workspace. "
                "Please add your database credentials in Developer → Database Connection."
            )
        _resolved = get_decrypted_db_config(workspace_db_config)
        _missing = [k for k in ("host", "database", "username", "password") if not _resolved.get(k)]
        if _missing:
            raise ValueError(
                f"Workspace database not fully configured (missing: {', '.join(_missing)}). "
                "Please complete your database credentials in Developer → Database Connection."
            )
    except ValueError as _ve:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(_ve))

    # Resolve the executing user (for audit trail)
    user_result = await db.execute(
        select(User).where(User.keycloak_id == current_user.user_id)
    )
    user = user_result.scalar_one_or_none()

    # Create execution record
    execution = AgentExecution(
        id=uuid.uuid4(),
        workspace_id=agent.workspace_id,
        agent_id=agent.id,
        user_id=str(user.id) if user else None,
        status=ExecutionStatus.running,
        retry_count=0,
    )

    db.add(execution)
    await db.commit()
    await db.refresh(execution)

    # Execute agent
    try:
        logger.info(f"Starting execution for agent: {agent.id}")

        # Build execution context with real workspace credentials
        context = AgentContext(
            workspace_id=str(agent.workspace_id),
            user_id=str(user.id) if user else str(current_user.user_id),
            user_input="",
            schema_metadata=workspace_schema,
            db_config=workspace_db_config,
        )
        
        # Load workflow
        logger.info("Loading workflow definition")
        workflow = AgentWorkflow(**agent.workflow_definition)
        logger.info(f"Workflow loaded: {workflow}")
        
        # Get engine
        logger.info(f"Creating engine instance for type: {agent.engine_type}")
        engine = agent_registry.create_instance(agent.engine_type)
        if not engine:
            raise Exception(f"Engine {agent.engine_type} not found")
        logger.info("Engine created successfully")
        
        # Retrieve relevant execution patterns from MCP for enhanced execution
        try:
            logger.info("Retrieving similar executions from MCP")
            similar_executions = await mcp_memory_service.retrieve_relevant_memories(
                db=db,
                agent_id=str(agent.id),
                intent=agent.workflow_definition.get("intent", {}).get("objective", ""),
                limit=5
            )
            logger.info(f"Found {len(similar_executions)} similar executions for agent: {agent.id}")
            
            # Enhance context with similar execution patterns
            context.session_context = context.session_context or {}
            context.session_context['similar_executions'] = similar_executions
            
        except Exception as e:
            logger.error(f"Failed to retrieve similar executions from MCP: {e}")
            # Continue without similar executions
        
        # Execute
        logger.info("Executing agent")
        result = await engine.execute_agent(workflow, context)
        logger.info(f"Execution result: success={result.success}")
        
        # Update execution record
        if result.success:
            execution.status = ExecutionStatus.completed
            # row_count may be top-level (report) or nested in query_results (analysis)
            execution.row_count = (
                result.data.get("row_count")
                or result.data.get("query_results", {}).get("row_count")
            ) if result.data else None
            execution.execution_time_ms = result.data.get("execution_time_ms") if result.data else None
            execution.execution_log = result.execution_log
        else:
            execution.status = ExecutionStatus.failed
            execution.error_message = result.error or "Execution failed"
            execution.execution_log = result.execution_log
        
        execution.completed_at = datetime.utcnow()
        
        await db.commit()
        await db.refresh(execution)
        
        # Store execution in MCP for learning (simplified for public access)
        try:
            await mcp_memory_service.store_execution_memory(
                db=db,
                agent_id=str(execution.agent_id),
                execution_id=str(execution.id),
                workspace_id="public-workspace",  # Default for public access
                intent=agent.workflow_definition.get("intent", {}).get("original_input", ""),
                sql_query=agent.workflow_definition.get("sql_query", ""),
                success=result.success,
                execution_time_ms=execution.execution_time_ms or 0,
                token_usage=0,  # Placeholder - would need to track this from the agent execution
                error_message=execution.error_message
            )
            logger.info(f"Stored execution in MCP: {execution.id}")
        except Exception as e:
            logger.error(f"Failed to store execution in MCP: {e}")
        
        # Store visualization patterns in MCP if execution was successful
        if result.success and result.data and result.data.get("chart_suggestions"):
            try:
                for suggestion in result.data.get("chart_suggestions", []):
                    await mcp_memory_service.store_visualization_pattern_memory(
                        db=db,
                        agent_id=str(execution.agent_id),
                        workspace_id="public-workspace",  # Default for public access
                        agent_type=agent.engine_type,
                        data_structure={"columns": result.data.get("query_results", {}).get("columns", []),
                                      "row_count": result.data.get("row_count") or result.data.get("query_results", {}).get("row_count", 0)},
                        recommended_chart=suggestion.get("type", "unknown"),
                        success_metric=1.0,  # Successful execution implies good visualization
                        metadata={
                            "execution_id": str(execution.id),
                            "chart_config": suggestion
                        }
                    )
                logger.info(f"Stored visualization patterns in MCP for execution: {execution.id}")
            except Exception as e:
                logger.error(f"Failed to store visualization patterns in MCP: {e}")
        
        logger.info(f"Execution completed: {execution.id} - {execution.status}")
        
        return ExecutionResponse(
            id=execution.id,
            agent_id=execution.agent_id,
            status=execution.status,
            row_count=execution.row_count,
            execution_time_ms=execution.execution_time_ms,
            data=result.data if result.success else None,
            error_message=execution.error_message,
            created_at=execution.created_at.isoformat(),
            completed_at=execution.completed_at.isoformat() if execution.completed_at else None
        )
        
    except Exception as e:
        logger.error(f"Execution failed: {e}")
        
        execution.status = ExecutionStatus.failed
        execution.error_message = str(e)
        execution.completed_at = datetime.utcnow()
        
        await db.commit()
        
        # Store failed execution in MCP for learning
        try:
            await mcp_memory_service.store_execution_memory(
                db=db,
                agent_id=str(execution.agent_id),
                execution_id=str(execution.id),
                workspace_id="public-workspace",  # Default for public access
                intent="unknown" if agent is None else agent.workflow_definition.get("intent", {}).get("objective", ""),
                sql_query="unknown" if agent is None else agent.workflow_definition.get("sql_query", ""),
                success=False,
                execution_time_ms=0,
                token_usage=0,
                error_message=str(e)
            )
            logger.info(f"Stored failed execution in MCP: {execution.id}")
        except Exception as ex:
            logger.error(f"Failed to store failed execution in MCP: {ex}")
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Execution failed: {str(e)}"
        )


@executions_router.get("/{execution_id}/results")
async def get_execution_results(
    execution_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """Get full results data for an execution — restricted to the caller's workspace."""
    await set_workspace_context(db, current_user.workspace_id)

    result = await db.execute(
        select(AgentExecution).where(AgentExecution.id == execution_id)
    )
    execution = result.scalar_one_or_none()

    if not execution:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Execution not found"
        )

    is_platform_admin = "platform_admin" in current_user.roles
    if not is_platform_admin:
        workspace_id = current_user.workspace_id
        if not workspace_id:
            user_lookup = await db.execute(
                select(User).where(User.keycloak_id == current_user.user_id)
            )
            _u = user_lookup.scalar_one_or_none()
            workspace_id = str(_u.workspace_id) if _u and _u.workspace_id else None
        if not workspace_id or str(execution.workspace_id) != workspace_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")

    return {
        "id": execution.id,
        "status": execution.status,
        "data": execution.result_data,
        "error": execution.error_message
    }


@executions_router.get("/", response_model=list[ExecutionResponse])
async def list_executions(
    agent_id: Optional[uuid.UUID] = None,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """List executions — scoped to the caller's workspace."""
    await set_workspace_context(db, current_user.workspace_id)

    is_platform_admin = "platform_admin" in current_user.roles

    # Resolve workspace
    workspace_id = current_user.workspace_id
    if not workspace_id and not is_platform_admin:
        user_lookup = await db.execute(
            select(User).where(User.keycloak_id == current_user.user_id)
        )
        _u = user_lookup.scalar_one_or_none()
        workspace_id = str(_u.workspace_id) if _u and _u.workspace_id else None

    query = select(AgentExecution)

    # Non-admins only see their own workspace executions
    if not is_platform_admin:
        if not workspace_id:
            return []
        query = query.where(AgentExecution.workspace_id == uuid.UUID(workspace_id))

    if agent_id:
        query = query.where(AgentExecution.agent_id == agent_id)

    query = query.order_by(AgentExecution.created_at.desc()).limit(100)
    
    result = await db.execute(query)
    executions = result.scalars().all()
    
    return [
        ExecutionResponse(
            id=e.id,
            agent_id=e.agent_id,
            status=e.status,
            row_count=e.row_count,
            execution_time_ms=e.execution_time_ms,
            data=None,
            error_message=e.error_message,
            created_at=e.created_at.isoformat(),
            completed_at=e.completed_at.isoformat() if e.completed_at else None
        )
        for e in executions
    ]


@executions_router.get("/{execution_id}/download/csv")
async def download_execution_csv(
    execution_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """
    Download execution results as CSV file
    """
    from fastapi.responses import StreamingResponse
    import csv
    import io
    
    # Get execution
    result = await db.execute(
        select(AgentExecution).where(AgentExecution.id == execution_id)
    )
    execution = result.scalar_one_or_none()
    
    if not execution:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Execution {execution_id} not found"
        )
    
    # Verify user has access
    user_result = await db.execute(
        select(User).where(User.keycloak_id == current_user.user_id)
    )
    user = user_result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Get agent to verify workspace
    agent_result = await db.execute(
        select(Agent).where(Agent.id == execution.agent_id)
    )
    agent = agent_result.scalar_one_or_none()
    
    if not agent or agent.workspace_id != user.workspace_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    # Check if execution has data
    if not execution.result_data or not execution.result_data.get("data"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No data available for download"
        )
    
    # Convert data to CSV
    data = execution.result_data.get("data", [])
    
    if not data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No data rows available"
        )
    
    # Create CSV in memory
    output = io.StringIO()
    
    # Get column names from first row
    if data:
        fieldnames = list(data[0].keys())
        writer = csv.DictWriter(output, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)
    
    # Prepare response
    output.seek(0)
    
    # Generate filename
    agent_name = agent.name.replace(" ", "_").lower()
    timestamp = execution.created_at.strftime("%Y%m%d_%H%M%S")
    filename = f"{agent_name}_{timestamp}.csv"
    
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={
            "Content-Disposition": f"attachment; filename={filename}"
        }
    )

