"""
Validation API Router
Provides blueprint validation and instruction validation endpoints.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import uuid
import logging

from database import get_db, set_tenant_context
from models import Tenant, InstructionValidation
from middleware.auth import get_current_user, TokenData
from services.blueprint_validator import get_blueprint_validator
from services.builder_orchestrator import get_builder_orchestrator

logger = logging.getLogger(__name__)

router = APIRouter()


# ========== Pydantic Schemas ==========

class ValidateSQLRequest(BaseModel):
    sql_query: str
    intent: Optional[Dict[str, Any]] = None


class ValidateSQLResponse(BaseModel):
    valid: bool
    score: float
    pass_threshold: int
    errors: List[str]
    warnings: List[str]
    dimension_scores: Dict[str, float]
    weights: Dict[str, int]


class ValidateInstructionRequest(BaseModel):
    instruction: str
    builder_type: Optional[str] = None


class ValidateInstructionResponse(BaseModel):
    intent_type: str
    confidence_score: float
    clarification_required: bool
    missing_info: List[str]
    risk_flags: List[str]
    recommended_builder: str
    auto_proceed: bool


# ========== Endpoints ==========

@router.post("/sql", response_model=ValidateSQLResponse)
async def validate_sql(
    request: ValidateSQLRequest,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """
    Validate a SQL query against the tenant's schema.

    Scoring Matrix:
    - Schema match: 30%
    - Relationship validity: 20%
    - Aggregation validity: 15%
    - Security compliance: 15%
    - Execution feasibility: 20%

    Pass threshold: 85+
    """
    await set_tenant_context(db, current_user.tenant_id)

    # Get tenant schema
    tenant_uuid = uuid.UUID(current_user.tenant_id) if isinstance(current_user.tenant_id, str) else current_user.tenant_id
    tenant_result = await db.execute(
        select(Tenant).where(Tenant.id == tenant_uuid)
    )
    tenant = tenant_result.scalar_one_or_none()

    if not tenant or not tenant.schema_metadata:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Schema not available. Please upload schema first."
        )

    # Validate
    validator = get_blueprint_validator()
    result = validator.validate_blueprint(
        sql_query=request.sql_query,
        schema_metadata=tenant.schema_metadata,
        intent=request.intent,
        tenant_id=current_user.tenant_id
    )

    return ValidateSQLResponse(**result)


@router.post("/instruction", response_model=ValidateInstructionResponse)
async def validate_instruction(
    request: ValidateInstructionRequest,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """
    Validate a user instruction before sending to a builder.

    Classifies intent, checks for risk flags, and determines if clarification is needed.
    Results are stored in instruction_validations for audit trail.
    """
    await set_tenant_context(db, current_user.tenant_id)

    # Get tenant schema for context
    tenant_uuid = uuid.UUID(current_user.tenant_id) if isinstance(current_user.tenant_id, str) else current_user.tenant_id
    tenant_result = await db.execute(
        select(Tenant).where(Tenant.id == tenant_uuid)
    )
    tenant = tenant_result.scalar_one_or_none()
    schema_metadata = tenant.schema_metadata if tenant else None

    # Classify instruction
    orchestrator = get_builder_orchestrator()
    result = await orchestrator.classify_instruction(
        instruction=request.instruction,
        schema_metadata=schema_metadata,
        manual_selection=request.builder_type
    )

    # Store validation result
    validation_record = InstructionValidation(
        tenant_id=tenant_uuid,
        instruction_text=request.instruction,
        intent_type=result["intent_type"],
        confidence_score=result["confidence_score"],
        clarification_required=result["clarification_required"],
        missing_info=result["missing_info"],
        risk_flags_json=result["risk_flags"],
        recommended_builder=result["recommended_builder"],
        scoring_breakdown=result["scoring_breakdown"]
    )
    db.add(validation_record)
    await db.commit()

    return ValidateInstructionResponse(
        intent_type=result["intent_type"],
        confidence_score=result["confidence_score"],
        clarification_required=result["clarification_required"],
        missing_info=result["missing_info"],
        risk_flags=result["risk_flags"],
        recommended_builder=result["recommended_builder"],
        auto_proceed=result["auto_proceed"]
    )
