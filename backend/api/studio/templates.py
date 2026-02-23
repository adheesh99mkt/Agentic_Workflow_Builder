"""
Agent Templates API Router
Provides prebuilt agent workflow templates and organization-specific templates
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
import json
import os
import logging

from backend.middleware.auth import get_current_user, TokenData
from backend.database import get_db
from backend.models import Agent, AgentSession, Workspace, User, SessionStatus, SessionType, AgentStatus

logger = logging.getLogger(__name__)

templates_router = APIRouter(prefix="/templates", tags=["templates"])


# Pydantic schemas
class AgentTemplate(BaseModel):
    id: str
    name: str
    description: str
    engine_type: str
    category: str
    tags: List[str]
    workflow_template: dict
    required_tables: List[str]
    required_columns: List[str]
    organization_type: Optional[str] = None


class TemplateListResponse(BaseModel):
    templates: List[AgentTemplate]
    total: int
    categories: List[str]
    organization_types: Optional[List[str]] = None


class CloneTemplateRequest(BaseModel):
    agent_name: Optional[str] = None
    initial_message: Optional[str] = None


class CloneTemplateResponse(BaseModel):
    agent_id: str
    session_id: str
    message: str
    next_steps: List[str]


# Load templates from JSON files
def load_templates(template_type: str = "agent") -> List[dict]:
    """Load agent templates from JSON file
    
    Args:
        template_type: 'agent' for generic templates, 'organization' for industry-specific
    """
    filename = "agent_templates.json" if template_type == "agent" else "organization_templates.json"
    template_file = os.path.join(
        os.path.dirname(__file__),
        "..",
        "templates",
        filename
    )
    
    try:
        with open(template_file, 'r') as f:
            templates = json.load(f)
        logger.info(f"Loaded {len(templates)} {template_type} templates")
        return templates
    except FileNotFoundError:
        logger.warning(f"{template_type} templates file not found")
        return []
    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse {template_type} templates: {e}")
        return []


@templates_router.get("/", response_model=TemplateListResponse)
async def list_templates(
    category: Optional[str] = None,
    engine_type: Optional[str] = None,
    organization_type: Optional[str] = None,
    template_type: str = "all",  # "all", "agent", "organization"
    current_user: TokenData = Depends(get_current_user)
):
    """
    List all available agent templates
    
    Optional filters:
    - category: Filter by category
    - engine_type: Filter by engine type (report, analysis)
    - organization_type: Filter by organization/industry type
    - template_type: "all", "agent", or "organization"
    """
    templates = []
    
    if template_type in ["all", "agent"]:
        templates.extend(load_templates("agent"))
    
    if template_type in ["all", "organization"]:
        templates.extend(load_templates("organization"))
    
    # Apply filters
    if category:
        templates = [t for t in templates if t.get("category") == category]
    
    if engine_type:
        templates = [t for t in templates if t.get("engine_type") == engine_type]
    
    if organization_type:
        templates = [t for t in templates if t.get("organization_type") == organization_type]
    
    # Get unique categories and organization types
    all_templates = templates if template_type != "all" else (load_templates("agent") + load_templates("organization"))
    categories = list(set(t.get("category") for t in all_templates if t.get("category")))
    org_types = list(set(t.get("organization_type") for t in all_templates if t.get("organization_type")))
    
    return TemplateListResponse(
        templates=[AgentTemplate(**t) for t in templates],
        total=len(templates),
        categories=sorted(categories),
        organization_types=sorted(org_types) if org_types else None
    )


@templates_router.get("/{template_id}", response_model=AgentTemplate)
async def get_template(
    template_id: str,
    current_user: TokenData = Depends(get_current_user)
):
    """
    Get a specific agent template by ID
    """
    # Search in both template files
    all_templates = load_templates("agent") + load_templates("organization")
    
    template = next((t for t in all_templates if t.get("id") == template_id), None)
    
    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Template '{template_id}' not found"
        )
    
    return AgentTemplate(**template)


@templates_router.get("/categories/list")
async def list_categories(
    current_user: TokenData = Depends(get_current_user)
):
    """
    Get list of all template categories and organization types
    """
    all_templates = load_templates("agent") + load_templates("organization")
    categories = {}
    org_types = {}
    
    for template in all_templates:
        # Process categories
        category = template.get("category", "other")
        if category not in categories:
            categories[category] = {
                "name": category,
                "count": 0,
                "engine_types": set()
            }
        categories[category]["count"] += 1
        categories[category]["engine_types"].add(template.get("engine_type"))
        
        # Process organization types
        org_type = template.get("organization_type")
        if org_type:
            if org_type not in org_types:
                org_types[org_type] = {
                    "name": org_type,
                    "count": 0,
                    "categories": set()
                }
            org_types[org_type]["count"] += 1
            org_types[org_type]["categories"].add(category)
    
    # Convert sets to lists
    for cat in categories.values():
        cat["engine_types"] = list(cat["engine_types"])
    
    for org in org_types.values():
        org["categories"] = list(org["categories"])
    
    return {
        "categories": list(categories.values()),
        "organization_types": list(org_types.values()),
        "total_templates": len(all_templates)
    }


@templates_router.post("/{template_id}/clone", response_model=CloneTemplateResponse)
async def clone_template(
    template_id: str,
    request: CloneTemplateRequest,
    current_user: TokenData = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Clone a template and create a draft agent with an agent session for customization
    
    Workflow:
    1. Find template
    2. Create draft agent from template
    3. Create agent session for conversational refinement
    4. Return session ID for chat interface
    """
    # Find template
    all_templates = load_templates("agent") + load_templates("organization")
    template = next((t for t in all_templates if t.get("id") == template_id), None)
    
    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Template '{template_id}' not found"
        )
    
    # Get user and workspace
    user_result = await db.execute(
        select(User).where(User.keycloak_id == current_user.user_id)
    )
    user = user_result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    workspace_result = await db.execute(
        select(Workspace).where(Workspace.id == user.workspace_id)
    )
    workspace = workspace_result.scalar_one_or_none()
    
    if not workspace:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workspace not found"
        )
    
    # Create draft agent from template
    agent_name = request.agent_name or f"{template['name']} (Draft)"
    
    # Transform template workflow into proper AgentWorkflow structure
    template_workflow = template["workflow_template"]
    
    # Create proper workflow definition with required fields
    workflow_definition = {
        "intent": template_workflow.get("intent", {
            "objective": f"Execute {template['name']} template",
            "description": template.get("description", "")
        }),
        "sql_query": template_workflow.get("sql_template", "SELECT 1"),  # Default query if not specified
        "validation_steps": template_workflow.get("validation_steps", [
            {"step": "schema_validation", "description": "Validate schema compatibility"},
            {"step": "safety_check", "description": "Perform safety checks"}
        ]),
        "explanation": template_workflow.get("explanation", f"Template-based agent for {template['name']}"),
        "preview_data": None,
        "metadata": template_workflow.get("metadata", {
            "template_id": template["id"],
            "template_name": template["name"],
            "category": template.get("category", "general")
        })
    }
    
    agent = Agent(
        workspace_id=workspace.id,
        name=agent_name,
        description=template.get("description", ""),
        engine_type=template.get("engine_type", "report"),  # Use template's own engine type
        workflow_definition=workflow_definition,
        created_by=user.id,
        status=AgentStatus.active,  # Active so it can be executed immediately
    )
    
    db.add(agent)
    await db.flush()  # Get agent ID
    await db.refresh(agent)  # Ensure agent has ID
    
    # Create agent session for refinement
    initial_context = {
        "template_id": template_id,
        "template_name": template["name"],
        "required_tables": template.get("required_tables", []),
        "required_columns": template.get("required_columns", []),
        "workflow_template": template["workflow_template"]
    }
    
    if request.initial_message:
        initial_context["initial_message"] = request.initial_message
    
    logger.info(f"Creating session with session_type: {SessionType.creation}")
    logger.info(f"SessionType.creation value: {SessionType.creation.value}")
    logger.info(f"SessionType.creation type: {type(SessionType.creation)}")
    
    session = AgentSession(
        workspace_id=workspace.id,
        user_id=user.id,
        agent_id=agent.id,
        session_type=SessionType.creation,
        status=SessionStatus.active,
        context=initial_context
    )
    
    logger.info(f"Session object created, session_type: {session.session_type}")
    logger.info(f"Session session_type type: {type(session.session_type)}")
    
    db.add(session)
    await db.commit()
    await db.refresh(session)
    
    logger.info(f"Cloned template {template_id} to agent {agent.id} with session {session.id}")
    
    return CloneTemplateResponse(
        agent_id=str(agent.id),
        session_id=str(session.id),
        message=f"Template '{template['name']}' cloned successfully! You can now customize it through the chat interface.",
        next_steps=[
            "Use the session_id to start a conversation",
            "Customize the agent by chatting (e.g., 'Change date range to 90 days')",
            "Preview results to verify the query",
            "Confirm to activate the agent"
        ]
    )


@templates_router.post("/{template_id}/instantiate")
async def instantiate_template(
    template_id: str,
    current_user: TokenData = Depends(get_current_user)
):
    """
    Instantiate a template into an agent workflow (legacy endpoint)
    
    This endpoint helps users create agents from templates
    Returns the workflow definition that can be used to create an agent
    """
    all_templates = load_templates("agent") + load_templates("organization")
    
    template = next((t for t in all_templates if t.get("id") == template_id), None)
    
    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Template '{template_id}' not found"
        )
    
    # Return the workflow template
    return {
        "template_id": template_id,
        "name": template.get("name"),
        "workflow": template.get("workflow_template"),
        "instructions": {
            "step_1": "Use POST /api/v1/templates/{template_id}/clone to create a draft agent",
            "step_2": "Customize the agent through the session chat interface",
            "step_3": "Confirm to activate the agent"
        },
        "required_tables": template.get("required_tables"),
        "required_columns": template.get("required_columns")
    }
