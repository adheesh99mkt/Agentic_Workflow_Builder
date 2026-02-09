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

from database import get_db, set_tenant_context
from models import Agent, AgentExecution, ExecutionStatus, Tenant, User, AgentStatus
from middleware.auth import get_current_user, TokenData
from agents.base import agent_registry, AgentContext, AgentWorkflow
import logging

logger = logging.getLogger(__name__)

router = APIRouter()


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


@router.post("/", response_model=ExecutionResponse, status_code=status.HTTP_201_CREATED)
async def execute_agent(
    exec_request: ExecutionRequest,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """
    Execute an agent
    
    Steps:
    1. Load agent workflow
    2. Create execution record
    3. Run agent engine
    4. Store results and logs
    5. Return execution result
    """
    await set_tenant_context(db, current_user.tenant_id)
    
    # Get agent
    agent_result = await db.execute(
        select(Agent).where(Agent.id == exec_request.agent_id)
    )
    agent = agent_result.scalar_one_or_none()
    
    if not agent:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Agent not found"
        )
    
    if agent.status != AgentStatus.ACTIVE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Agent is {agent.status}"
        )
    
    # Get tenant and user
    tenant_uuid = uuid.UUID(current_user.tenant_id) if isinstance(current_user.tenant_id, str) else current_user.tenant_id
    tenant_result = await db.execute(
        select(Tenant).where(Tenant.id == tenant_uuid)
    )
    tenant = tenant_result.scalar_one()
    
    user_keycloak_id = uuid.UUID(current_user.user_id) if isinstance(current_user.user_id, str) else current_user.user_id
    user_result = await db.execute(
        select(User).where(User.keycloak_id == user_keycloak_id)
    )
    user = user_result.scalar_one()
    
    # Create execution record
    execution = AgentExecution(
        tenant_id=tenant.id,
        agent_id=agent.id,
        user_id=user.id,
        status=ExecutionStatus.RUNNING,
        retry_count=0
    )
    
    db.add(execution)
    await db.commit()
    await db.refresh(execution)
    
    # Execute agent
    try:
        # Create context
        context = AgentContext(
            tenant_id=current_user.tenant_id,
            user_id=current_user.user_id,
            user_input="",  # Not needed for execution
            schema_metadata=tenant.schema_metadata,
            db_config=tenant.db_config
        )
        
        # Load workflow
        workflow = AgentWorkflow(**agent.workflow_definition)
        
        # Get engine
        engine = agent_registry.create_instance(agent.engine_type)
        if not engine:
            raise Exception(f"Engine {agent.engine_type} not found")
        
        # Execute
        result = await engine.execute_agent(workflow, context)
        
        # Update execution record
        if result.success:
            execution.status = ExecutionStatus.COMPLETED
            execution.row_count = result.data.get("row_count") if result.data else None
            execution.execution_time_ms = result.data.get("execution_time_ms") if result.data else None
            execution.execution_log = result.execution_log
        else:
            execution.status = ExecutionStatus.FAILED
            execution.error_message = result.error
            execution.execution_log = result.execution_log
        
        execution.completed_at = datetime.utcnow()
        
        await db.commit()
        await db.refresh(execution)
        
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
        
        execution.status = ExecutionStatus.FAILED
        execution.error_message = str(e)
        execution.completed_at = datetime.utcnow()
        
        await db.commit()
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Execution failed: {str(e)}"
        )


@router.get("/{execution_id}/results")
async def get_execution_results(
    execution_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """Get full results data for an execution"""
    
    await set_tenant_context(db, current_user.tenant_id)
    
    result = await db.execute(
        select(AgentExecution).where(AgentExecution.id == execution_id)
    )
    execution = result.scalar_one_or_none()
    
    if not execution:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Execution not found"
        )
    
    return {
        "id": execution.id,
        "status": execution.status,
        "data": execution.result_data,
        "error": execution.error_message
    }


@router.get("/", response_model=list[ExecutionResponse])
async def list_executions(
    agent_id: Optional[uuid.UUID] = None,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """List executions (optionally filtered by agent)"""
    
    await set_tenant_context(db, current_user.tenant_id)
    
    query = select(AgentExecution)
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


@router.get("/{execution_id}/download/csv")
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
    
    # Get agent to verify tenant
    agent_result = await db.execute(
        select(Agent).where(Agent.id == execution.agent_id)
    )
    agent = agent_result.scalar_one_or_none()
    
    if not agent or agent.tenant_id != user.tenant_id:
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

