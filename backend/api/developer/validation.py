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

from backend.database import get_db, set_workspace_context
from backend.models import Workspace, InstructionValidation
from backend.middleware.auth import get_current_user, TokenData
from backend.services.studio import blueprint_validator_service, builder_orchestrator_service

logger = logging.getLogger(__name__)

validation_router = APIRouter(prefix="/validation", tags=["validation"])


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

@validation_router.post("/sql", response_model=ValidateSQLResponse)
async def validate_sql(
    request: ValidateSQLRequest,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """
    Validate a SQL query against the workspace's schema.

    Scoring Matrix:
    - Schema match: 30%
    - Relationship validity: 20%
    - Aggregation validity: 15%
    - Security compliance: 15%
    - Execution feasibility: 20%

    Pass threshold: 85+
    """
    await set_workspace_context(db, current_user.workspace_id)

    # Get workspace schema
    workspace_uuid = uuid.UUID(current_user.workspace_id) if isinstance(current_user.workspace_id, str) else current_user.workspace_id
    workspace_result = await db.execute(
        select(Workspace).where(Workspace.id == workspace_uuid)
    )
    workspace = workspace_result.scalar_one_or_none()

    if not workspace or not workspace.schema_metadata:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Schema not available. Please upload schema first."
        )

    # Validate
    validator = get_blueprint_validator()
    result = validator.validate_blueprint(
        sql_query=request.sql_query,
        schema_metadata=workspace.schema_metadata,
        intent=request.intent,
        workspace_id=current_user.workspace_id
    )

    return ValidateSQLResponse(**result)


@validation_router.post("/instruction", response_model=ValidateInstructionResponse)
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
    await set_workspace_context(db, current_user.workspace_id)

    # Get workspace schema for context
    workspace_uuid = uuid.UUID(current_user.workspace_id) if isinstance(current_user.workspace_id, str) else current_user.workspace_id
    workspace_result = await db.execute(
        select(Workspace).where(Workspace.id == workspace_uuid)
    )
    workspace = workspace_result.scalar_one_or_none()
    schema_metadata = workspace.schema_metadata if workspace else None

    # Classify instruction
    orchestrator = get_builder_orchestrator()
    result = await orchestrator.classify_instruction(
        instruction=request.instruction,
        schema_metadata=schema_metadata,
        manual_selection=request.builder_type
    )

    # Store validation result
    validation_record = InstructionValidation(
        workspace_id=workspace_uuid,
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
