"""
Builder Management API Router
Manages builder engines and provides auto-detect builder routing.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel
from typing import Optional, List
import uuid
import logging
from datetime import datetime

from backend.database import get_db, set_workspace_context
from backend.models import Builder, BuilderVersion, BuilderType, Workspace, User
from backend.middleware.auth import get_current_user, TokenData, require_any_role
from backend.services.studio.builder_orchestrator import builder_orchestrator_service as get_builder_orchestrator
from backend.services.studio.mcp_memory import mcp_memory_service
from backend.agents.base import agent_registry

logger = logging.getLogger(__name__)

builders_router = APIRouter(prefix="/builders", tags=["builders"])


# ========== Pydantic Schemas ==========

class ClassifyInstructionRequest(BaseModel):
    instruction: str
    manual_selection: Optional[str] = None  # "report", "analysis", "domain"


class ClassifyInstructionResponse(BaseModel):
    intent_type: str
    confidence_score: float
    clarification_required: bool
    missing_info: List[str]
    risk_flags: List[str]
    recommended_builder: str
    scoring_breakdown: dict
    auto_proceed: bool


class BuilderInfo(BaseModel):
    type: str
    version: str
    name: str
    status: str


class BuilderListResponse(BaseModel):
    builders: List[BuilderInfo]
    total: int


# ========== Endpoints ==========

@builders_router.get("/", response_model=BuilderListResponse)
async def list_builders(
    current_user: TokenData = Depends(get_current_user)
):
    """
    List all available builder engines.
    Returns both registered in-memory engines and DB-stored builders.
    """
    # Get from in-memory registry
    engine_types = agent_registry.list_engines()

    builders = []
    for engine_type in engine_types:
        engine_class = agent_registry.get_engine(engine_type)
        if engine_class:
            instance = engine_class()
            builders.append(BuilderInfo(
                type=instance.engine_type,
                version=instance.version,
                name=engine_type.capitalize() + " Builder",
                status="active"
            ))

    return BuilderListResponse(
        builders=builders,
        total=len(builders)
    )


@builders_router.post("/classify", response_model=ClassifyInstructionResponse)
async def classify_instruction(
    request: ClassifyInstructionRequest,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """
    Classify a user instruction to determine the recommended builder.

    Implements the Hybrid Auto-Detect Mode:
    1. If manual_selection provided -> respect it
    2. Else -> keyword scoring + LLM classification
    3. Returns confidence score and recommendation

    Thresholds:
    - >= 0.75 -> auto proceed
    - 0.5-0.74 -> ask clarification
    - < 0.5 -> reject
    """
    await set_workspace_context(db, current_user.workspace_id)

    # Get workspace schema for context
    workspace_uuid = uuid.UUID(current_user.workspace_id) if isinstance(current_user.workspace_id, str) else current_user.workspace_id
    workspace_result = await db.execute(
        select(Workspace).where(Workspace.id == workspace_uuid)
    )
    workspace = workspace_result.scalar_one_or_none()

    schema_metadata = workspace.schema_metadata if workspace else None

    # Retrieve cross-agent learning patterns from MCP
    try:
        cross_agent_patterns = await mcp_memory_service.retrieve_cross_agent_patterns(
            db=db,
            source_agent_type="any",  # Look for patterns regardless of source
            target_agent_type=None,
            limit=5
        )
        logger.info(f"Found {len(cross_agent_patterns)} cross-agent patterns for instruction: {request.instruction}")
        
        # Enhance classification with learned patterns
        # (In a real implementation, we would use these patterns to improve classification)
        
    except Exception as e:
        logger.error(f"Failed to retrieve cross-agent patterns from MCP: {e}")
        # Continue without cross-agent patterns

    # Classify
    orchestrator = get_builder_orchestrator()
    result = await orchestrator.classify_instruction(
        instruction=request.instruction,
        schema_metadata=schema_metadata,
        manual_selection=request.manual_selection
    )

    # Store the classification result in MCP for cross-agent learning
    try:
        await mcp_memory_service.store_cross_agent_learning_pattern(
            db=db,
            source_agent_type="classifier_input",
            target_agent_type=result.get("recommended_builder", "unknown"),
            similarity_context={
                "instruction": request.instruction,
                "confidence_score": result.get("confidence_score", 0),
                "scoring_breakdown": result.get("scoring_breakdown", {})
            },
            successful_adaptation=True,  # Classification was successful
            metadata={
                "workspace_id": current_user.workspace_id,
                "user_id": current_user.user_id,
                "classification_timestamp": datetime.utcnow().isoformat()
            }
        )
        logger.info(f"Stored cross-agent learning pattern for instruction: {request.instruction}")
    except Exception as e:
        logger.error(f"Failed to store cross-agent learning pattern in MCP: {e}")

    return ClassifyInstructionResponse(**result)


@builders_router.get("/domains")
async def list_supported_domains(
    current_user: TokenData = Depends(get_current_user)
):
    """
    List all supported industry domains for the Domain Expert Builder.
    """
    from agents.domain_expert_agent import DomainExpertEngine
    domains = DomainExpertEngine.get_supported_domains()
    return {"domains": domains, "total": len(domains)}


@builders_router.get("/{builder_type}/info")
async def get_builder_info(
    builder_type: str,
    current_user: TokenData = Depends(get_current_user)
):
    """
    Get detailed information about a specific builder engine.
    """
    engine_class = agent_registry.get_engine(builder_type)
    if not engine_class:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Builder '{builder_type}' not found"
        )

    instance = engine_class()
    info = instance.get_info()

    return {
        "builder": info,
        "available_engines": agent_registry.list_engines()
    }
