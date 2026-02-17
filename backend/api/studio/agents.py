"""
Agents API Router
Create and manage AI agents
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel
from typing import Optional
import uuid
from datetime import datetime

from backend.database import get_db, set_workspace_context
from backend.models import Agent, AgentStatus, Workspace, User
from backend.middleware.auth import get_current_user, TokenData, require_any_permission
from backend.agents.base import agent_registry, AgentContext
from backend.services.studio.mcp_memory import mcp_memory_service
import logging

logger = logging.getLogger(__name__)

agents_router = APIRouter(prefix="/agents", tags=["agents"])


class AgentCreateRequest(BaseModel):
    engine_type: str
    name: str
    description: Optional[str] = None
    user_input: str  # Natural language description


class AgentResponse(BaseModel):
    id: uuid.UUID
    name: str
    description: Optional[str]
    engine_type: str
    status: AgentStatus
    workflow_definition: dict
    created_at: str
    
    class Config:
        from_attributes = True


@agents_router.post("/", response_model=AgentResponse, status_code=status.HTTP_201_CREATED)
async def create_agent(
    agent_data: AgentCreateRequest,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(require_any_permission(["agent.create", "create_agent"]))
):
    """
    Create new agent through AI-guided workflow
    
    Steps:
    1. Validate engine type
    2. Get workspace schema
    3. Run agent creation pipeline
    4. Store workflow (after human confirmation)
    """
    await set_workspace_context(db, current_user.workspace_id)
    
    # Validate engine
    if agent_data.engine_type not in agent_registry.list_engines():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unknown engine type: {agent_data.engine_type}"
        )
    
    # Get workspace
    workspace_uuid = uuid.UUID(current_user.workspace_id) if isinstance(current_user.workspace_id, str) else current_user.workspace_id
    workspace_result = await db.execute(
        select(Workspace).where(Workspace.id == workspace_uuid)
    )
    workspace = workspace_result.scalar_one()
    
    if not workspace.schema_metadata:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Please upload schema first"
        )
    
    # Get user
    user_keycloak_id = uuid.UUID(current_user.user_id) if isinstance(current_user.user_id, str) else current_user.user_id
    user_result = await db.execute(
        select(User).where(User.keycloak_id == user_keycloak_id)
    )
    user = user_result.scalar_one()
    
    # Create agent context
    context = AgentContext(
        workspace_id=current_user.workspace_id,
        user_id=current_user.user_id,
        user_input=agent_data.user_input,
        schema_metadata=workspace.schema_metadata,
        db_config=workspace.db_config
    )
    
    # Retrieve similar agent workflows from MCP for enhanced creation
    try:
        similar_workflows = await mcp_memory_service.retrieve_similar_agent_workflows(
            db=db,
            user_input=agent_data.user_input,
            agent_type=agent_data.engine_type,
            workspace_id=current_user.workspace_id,
            threshold=0.7,
            limit=3
        )
        logger.info(f"Found {len(similar_workflows)} similar workflows for input: {agent_data.user_input}")
        
        # Enhance context with similar workflows
        context.session_context = context.session_context or {}
        context.session_context['similar_workflows'] = [wf[0] for wf in similar_workflows]  # Extract workflow data
        context.session_context['similar_scores'] = [wf[1] for wf in similar_workflows]  # Extract similarity scores
        
    except Exception as e:
        logger.error(f"Failed to retrieve similar workflows from MCP: {e}")
        # Continue without similar workflows
    
    # Run agent creation pipeline
    engine = agent_registry.create_instance(agent_data.engine_type)
    
    try:
        workflow = await engine.create_agent(context)
    except Exception as e:
        logger.error(f"Agent creation failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Agent creation failed: {str(e)}"
        )
    
    # Create agent record
    new_agent = Agent(
        workspace_id=workspace.id,
        engine_type=agent_data.engine_type,
        engine_version=engine.version,
        name=agent_data.name,
        description=agent_data.description,
        workflow_definition=workflow.dict(),
        status=AgentStatus.ACTIVE,
        created_by=user.id
    )
    
    db.add(new_agent)
    await db.commit()
    await db.refresh(new_agent)
    
    # Store agent creation in MCP for learning
    try:
        await mcp_memory_service.store_agent_creation_memory(
            db=db,
            agent_id=str(new_agent.id),
            workspace_id=current_user.workspace_id,
            user_input=agent_data.user_input,
            agent_type=agent_data.engine_type,
            workflow_definition=workflow.dict(),
            success=True,
            metadata={
                "created_by": current_user.user_id,
                "engine_version": engine.version,
                "creation_time": datetime.utcnow().isoformat()
            }
        )
        logger.info(f"Stored agent creation in MCP: {new_agent.id}")
    except Exception as e:
        logger.error(f"Failed to store agent creation in MCP: {e}")
    
    logger.info(f"Created agent: {new_agent.name} ({new_agent.id})")
    
    return AgentResponse(
        id=new_agent.id,
        name=new_agent.name,
        description=new_agent.description,
        engine_type=new_agent.engine_type,
        status=new_agent.status,
        workflow_definition=new_agent.workflow_definition,
        created_at=new_agent.created_at.isoformat()
    )


@agents_router.get("/{agent_id}", response_model=AgentResponse)
async def get_agent(
    agent_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """Get agent by ID"""
    
    await set_workspace_context(db, current_user.workspace_id)
    
    result = await db.execute(
        select(Agent).where(Agent.id == agent_id)
    )
    agent = result.scalar_one_or_none()
    
    if not agent:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Agent not found"
        )
    
    return AgentResponse(
        id=agent.id,
        name=agent.name,
        description=agent.description,
        engine_type=agent.engine_type,
        status=agent.status,
        workflow_definition=agent.workflow_definition,
        created_at=agent.created_at.isoformat()
    )


@agents_router.get("/", response_model=list[AgentResponse])
async def list_agents(
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """List all agents in workspace"""
    
    await set_workspace_context(db, current_user.workspace_id)
    
    result = await db.execute(select(Agent))
    agents = result.scalars().all()
    
    return [
        AgentResponse(
            id=a.id,
            name=a.name,
            description=a.description,
            engine_type=a.engine_type,
            status=a.status,
            workflow_definition=a.workflow_definition,
            created_at=a.created_at.isoformat()
        )
        for a in agents
    ]


@agents_router.delete("/{agent_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_agent(
    agent_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(require_any_permission(["agent.delete", "delete_agent"]))
):
    """Delete agent"""
    
    await set_workspace_context(db, current_user.workspace_id)
    
    result = await db.execute(
        select(Agent).where(Agent.id == agent_id)
    )
    agent = result.scalar_one_or_none()
    
    if not agent:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Agent not found"
        )
    
    await db.delete(agent)
    await db.commit()
    
    logger.info(f"Deleted agent: {agent.name}")
