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

from database import get_db, set_tenant_context
from models import Builder, BuilderVersion, BuilderType, Tenant, User
from middleware.auth import get_current_user, TokenData, require_any_role
from services.builder_orchestrator import get_builder_orchestrator
from agents.base import agent_registry

logger = logging.getLogger(__name__)

router = APIRouter()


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

@router.get("/", response_model=BuilderListResponse)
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


@router.post("/classify", response_model=ClassifyInstructionResponse)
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
    await set_tenant_context(db, current_user.tenant_id)

    # Get tenant schema for context
    tenant_uuid = uuid.UUID(current_user.tenant_id) if isinstance(current_user.tenant_id, str) else current_user.tenant_id
    tenant_result = await db.execute(
        select(Tenant).where(Tenant.id == tenant_uuid)
    )
    tenant = tenant_result.scalar_one_or_none()

    schema_metadata = tenant.schema_metadata if tenant else None

    # Classify
    orchestrator = get_builder_orchestrator()
    result = await orchestrator.classify_instruction(
        instruction=request.instruction,
        schema_metadata=schema_metadata,
        manual_selection=request.manual_selection
    )

    return ClassifyInstructionResponse(**result)


@router.get("/domains")
async def list_supported_domains(
    current_user: TokenData = Depends(get_current_user)
):
    """
    List all supported industry domains for the Domain Expert Builder.
    """
    from agents.domain_expert_agent import DomainExpertEngine
    domains = DomainExpertEngine.get_supported_domains()
    return {"domains": domains, "total": len(domains)}


@router.get("/{builder_type}/info")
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
