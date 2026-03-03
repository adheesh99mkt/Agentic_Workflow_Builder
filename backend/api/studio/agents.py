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

from backend.database import get_db
from backend.models import Agent, AgentStatus, Workspace, User
from backend.middleware.auth import get_current_user, TokenData
from backend.agents.base import agent_registry, AgentContext
from backend.services.studio.mcp_memory import mcp_memory_service
from backend.services.studio.rate_limit_service import rate_limit_service
import logging

logger = logging.getLogger(__name__)

agents_router = APIRouter(prefix="/agents", tags=["agents"])


async def _resolve_workspace_id(current_user: TokenData, db: AsyncSession) -> str | None:
    """Return the workspace UUID string for the current user.

    Tries the JWT claim first; falls back to a DB lookup so the header
    being absent never causes a silent data leak.
    """
    if current_user.workspace_id:
        return current_user.workspace_id
    if current_user.user_id:
        user_result = await db.execute(
            select(User).where(User.keycloak_id == current_user.user_id)
        )
        user = user_result.scalar_one_or_none()
        if user and user.workspace_id:
            return str(user.workspace_id)
    return None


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
    current_user: TokenData = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Create new agent through AI-guided workflow.

    Pipeline:
    1. Validate engine type
    2. Fetch authenticated user + workspace (for db_config and schema_metadata)
    3. Run agent creation pipeline (LLM-driven: intent → schema match → SQL → validate)
    4. Persist agent record in the user's workspace
    """
    # Check rate limit
    if not rate_limit_service.check_rate_limit(current_user.user_id, 'agent_creation'):
        rate_limit_service.raise_rate_limit_exception(current_user.user_id, 'agent_creation')
    
    # Validate engine
    if agent_data.engine_type not in agent_registry.list_engines():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unknown engine type: {agent_data.engine_type}. "
                   f"Supported: {list(agent_registry.list_engines())}",
        )

    logger.info(f"Creating agent '{agent_data.name}' (engine={agent_data.engine_type})")

    # Fetch user from DB
    user_result = await db.execute(
        select(User).where(User.keycloak_id == current_user.user_id)
    )
    user = user_result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    # Fetch user's workspace (with db_config + schema_metadata)
    workspace_result = await db.execute(
        select(Workspace).where(Workspace.id == user.workspace_id)
    )
    workspace = workspace_result.scalar_one_or_none()
    if not workspace:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workspace not found")

    # Build agent context with real workspace data
    context = AgentContext(
        workspace_id=str(workspace.id),
        user_id=str(user.id),
        user_input=agent_data.user_input,
        schema_metadata=workspace.schema_metadata or {},
        db_config=workspace.db_config or {},
    )

    # Retrieve similar workflows from MCP memory for context enrichment
    try:
        similar_workflows = await mcp_memory_service.retrieve_similar_agent_workflows(
            db=db,
            user_input=agent_data.user_input,
            agent_type=agent_data.engine_type,
            workspace_id=str(workspace.id),
            threshold=0.7,
            limit=3,
        )
        context.session_context = context.session_context or {}
        context.session_context["similar_workflows"] = [wf[0] for wf in similar_workflows]
        context.session_context["similar_scores"] = [wf[1] for wf in similar_workflows]
        logger.info(f"Found {len(similar_workflows)} similar workflows in MCP")
    except Exception as e:
        logger.warning(f"MCP workflow retrieval skipped: {e}")

    # Run the agent creation pipeline
    engine = agent_registry.create_instance(agent_data.engine_type)
    try:
        workflow = await engine.create_agent(context)
    except Exception as e:
        logger.error(f"Agent creation pipeline failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Agent creation failed: {str(e)}",
        )

    # Persist the agent in the user's workspace
    new_agent = Agent(
        id=uuid.uuid4(),
        workspace_id=workspace.id,
        engine_type=agent_data.engine_type,
        engine_version=engine.version,
        name=agent_data.name,
        description=agent_data.description,
        workflow_definition=workflow.dict(),
        status=AgentStatus.active,
        created_by=user.id,
    )

    db.add(new_agent)
    await db.commit()
    await db.refresh(new_agent)

    # Store creation in MCP for future learning
    try:
        await mcp_memory_service.store_agent_creation_memory(
            db=db,
            agent_id=str(new_agent.id),
            workspace_id=str(workspace.id),
            user_input=agent_data.user_input,
            agent_type=agent_data.engine_type,
            workflow_definition=workflow.dict(),
            success=True,
            metadata={
                "created_by": str(user.id),
                "engine_version": engine.version,
                "creation_time": datetime.utcnow().isoformat(),
            },
        )
    except Exception as e:
        logger.warning(f"MCP creation memory store skipped: {e}")

    logger.info(f"Created agent: {new_agent.name} ({new_agent.id}) in workspace {workspace.id}")

    return AgentResponse(
        id=new_agent.id,
        name=new_agent.name,
        description=new_agent.description,
        engine_type=new_agent.engine_type,
        status=new_agent.status,
        workflow_definition=new_agent.workflow_definition,
        created_at=new_agent.created_at.isoformat(),
    )


@agents_router.get("/{agent_id}", response_model=AgentResponse)
async def get_agent(
    agent_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user),
):
    """Get agent by ID — restricted to the caller's workspace."""
    result = await db.execute(select(Agent).where(Agent.id == agent_id))
    agent = result.scalar_one_or_none()

    if not agent:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Agent not found")

    is_platform_admin = "platform_admin" in current_user.roles
    if not is_platform_admin:
        workspace_id = await _resolve_workspace_id(current_user, db)
        if not workspace_id or str(agent.workspace_id) != workspace_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")

    return AgentResponse(
        id=agent.id,
        name=agent.name,
        description=agent.description,
        engine_type=agent.engine_type,
        status=agent.status,
        workflow_definition=agent.workflow_definition,
        created_at=agent.created_at.isoformat(),
    )


@agents_router.get("/", response_model=list[AgentResponse])
async def list_agents(
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user),
):
    """List agents — scoped to the caller's workspace (platform_admin sees all)."""
    is_platform_admin = "platform_admin" in current_user.roles

    if is_platform_admin:
        result = await db.execute(select(Agent))
        agents = result.scalars().all()
    else:
        workspace_id = await _resolve_workspace_id(current_user, db)
        if not workspace_id:
            return []
        result = await db.execute(
            select(Agent).where(Agent.workspace_id == uuid.UUID(workspace_id))
        )
        agents = result.scalars().all()

    return [
        AgentResponse(
            id=a.id,
            name=a.name,
            description=a.description,
            engine_type=a.engine_type,
            status=a.status,
            workflow_definition=a.workflow_definition,
            created_at=a.created_at.isoformat(),
        )
        for a in agents
    ]


@agents_router.delete("/{agent_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_agent(
    agent_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user),
):
    """Delete agent — only allowed for agents in the caller's workspace."""
    result = await db.execute(select(Agent).where(Agent.id == agent_id))
    agent = result.scalar_one_or_none()

    if not agent:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Agent not found")

    is_platform_admin = "platform_admin" in current_user.roles
    if not is_platform_admin:
        workspace_id = await _resolve_workspace_id(current_user, db)
        if not workspace_id or str(agent.workspace_id) != workspace_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")

    await db.delete(agent)
    await db.commit()

    logger.info(f"Deleted agent: {agent.name} ({agent_id})")
