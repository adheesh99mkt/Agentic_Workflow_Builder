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

from database import get_db, set_tenant_context
from models import Agent, AgentStatus, Tenant, User
from middleware.auth import get_current_user, TokenData, require_any_role
from agents.base import agent_registry, AgentContext
import logging

logger = logging.getLogger(__name__)

router = APIRouter()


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


@router.post("/", response_model=AgentResponse, status_code=status.HTTP_201_CREATED)
async def create_agent(
    agent_data: AgentCreateRequest,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(require_any_role(["platform_admin", "consumer_admin", "tenant_admin", "tenant_user", "tenant_analyst"]))
):
    """
    Create new agent through AI-guided workflow
    
    Steps:
    1. Validate engine type
    2. Get tenant schema
    3. Run agent creation pipeline
    4. Store workflow (after human confirmation)
    """
    await set_tenant_context(db, current_user.tenant_id)
    
    # Validate engine
    if agent_data.engine_type not in agent_registry.list_engines():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unknown engine type: {agent_data.engine_type}"
        )
    
    # Get tenant
    tenant_uuid = uuid.UUID(current_user.tenant_id) if isinstance(current_user.tenant_id, str) else current_user.tenant_id
    tenant_result = await db.execute(
        select(Tenant).where(Tenant.id == tenant_uuid)
    )
    tenant = tenant_result.scalar_one()
    
    if not tenant.schema_metadata:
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
        tenant_id=current_user.tenant_id,
        user_id=current_user.user_id,
        user_input=agent_data.user_input,
        schema_metadata=tenant.schema_metadata,
        db_config=tenant.db_config
    )
    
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
        tenant_id=tenant.id,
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


@router.get("/{agent_id}", response_model=AgentResponse)
async def get_agent(
    agent_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """Get agent by ID"""
    
    await set_tenant_context(db, current_user.tenant_id)
    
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


@router.get("/", response_model=list[AgentResponse])
async def list_agents(
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """List all agents in tenant"""
    
    await set_tenant_context(db, current_user.tenant_id)
    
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


@router.delete("/{agent_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_agent(
    agent_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(require_any_role(["platform_admin", "consumer_admin", "tenant_admin"]))
):
    """Delete agent"""
    
    await set_tenant_context(db, current_user.tenant_id)
    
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
