"""
Schema Intelligence API Router
Provides endpoints for semantic schema processing, entity management,
relationship inference, and schema compression.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import uuid
import logging

from database import get_db, set_tenant_context
from models import Tenant, SchemaEntity, SchemaRelationship, SchemaOverride
from middleware.auth import get_current_user, TokenData, require_any_role
from services.schema_intelligence import get_schema_intelligence

logger = logging.getLogger(__name__)

router = APIRouter()


# ========== Pydantic Schemas ==========

class ProcessSchemaResponse(BaseModel):
    entities: List[Dict[str, Any]]
    relationships: List[Dict[str, Any]]
    compressed_schema: str
    overall_confidence: float
    statistics: Dict[str, Any]


class RelevantSchemaRequest(BaseModel):
    user_input: str
    max_entities: int = 10


class RelevantSchemaResponse(BaseModel):
    entities: List[Dict[str, Any]]
    relationships: List[Dict[str, Any]]
    compressed_schema: str
    filtered_count: int
    total_count: int


class SchemaOverrideRequest(BaseModel):
    entity_or_attribute_id: str
    override_type: str  # entity_label, attribute_label, relationship, etc.
    override_definition: Dict[str, Any]


# ========== Endpoints ==========

@router.post("/process", response_model=ProcessSchemaResponse)
async def process_schema(
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """
    Process the tenant's raw schema through the Schema Intelligence pipeline.

    Pipeline:
    1. Type normalization
    2. Semantic entity tagging
    3. Semantic attribute tagging
    4. Relationship inference
    5. Schema compression
    6. Confidence scoring

    The result is a semantic schema that can be used by builders.
    Raw schema is NEVER sent to LLM - only the compressed semantic version.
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
            detail="Schema not available. Please upload or introspect schema first."
        )

    # Process through intelligence pipeline
    intelligence = get_schema_intelligence()
    result = intelligence.process_schema(tenant.schema_metadata)

    return ProcessSchemaResponse(**result)


@router.post("/relevant", response_model=RelevantSchemaResponse)
async def get_relevant_schema(
    request: RelevantSchemaRequest,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """
    Get only the schema entities relevant to a user's request.
    This further reduces token usage by filtering to relevant tables.
    """
    await set_tenant_context(db, current_user.tenant_id)

    tenant_uuid = uuid.UUID(current_user.tenant_id) if isinstance(current_user.tenant_id, str) else current_user.tenant_id
    tenant_result = await db.execute(
        select(Tenant).where(Tenant.id == tenant_uuid)
    )
    tenant = tenant_result.scalar_one_or_none()

    if not tenant or not tenant.schema_metadata:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Schema not available"
        )

    intelligence = get_schema_intelligence()

    # First process the full schema
    processed = intelligence.process_schema(tenant.schema_metadata)

    # Then filter to relevant entities
    relevant = intelligence.get_relevant_entities(
        processed,
        request.user_input,
        request.max_entities
    )

    return RelevantSchemaResponse(**relevant)


@router.get("/entities")
async def list_entities(
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """
    List all semantic entities (tables) for the current tenant's schema.
    """
    await set_tenant_context(db, current_user.tenant_id)

    tenant_uuid = uuid.UUID(current_user.tenant_id) if isinstance(current_user.tenant_id, str) else current_user.tenant_id
    tenant_result = await db.execute(
        select(Tenant).where(Tenant.id == tenant_uuid)
    )
    tenant = tenant_result.scalar_one_or_none()

    if not tenant or not tenant.schema_metadata:
        return {"entities": [], "total": 0}

    intelligence = get_schema_intelligence()
    processed = intelligence.process_schema(tenant.schema_metadata)

    return {
        "entities": processed["entities"],
        "total": len(processed["entities"]),
        "overall_confidence": processed["overall_confidence"]
    }


@router.get("/relationships")
async def list_relationships(
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """
    List all inferred and explicit relationships for the tenant's schema.
    """
    await set_tenant_context(db, current_user.tenant_id)

    tenant_uuid = uuid.UUID(current_user.tenant_id) if isinstance(current_user.tenant_id, str) else current_user.tenant_id
    tenant_result = await db.execute(
        select(Tenant).where(Tenant.id == tenant_uuid)
    )
    tenant = tenant_result.scalar_one_or_none()

    if not tenant or not tenant.schema_metadata:
        return {"relationships": [], "total": 0}

    intelligence = get_schema_intelligence()
    processed = intelligence.process_schema(tenant.schema_metadata)

    return {
        "relationships": processed["relationships"],
        "total": len(processed["relationships"]),
        "statistics": processed["statistics"]
    }


@router.get("/compressed")
async def get_compressed_schema(
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """
    Get the token-optimized compressed schema summary.
    This is what gets sent to LLM instead of raw schema.
    """
    await set_tenant_context(db, current_user.tenant_id)

    tenant_uuid = uuid.UUID(current_user.tenant_id) if isinstance(current_user.tenant_id, str) else current_user.tenant_id
    tenant_result = await db.execute(
        select(Tenant).where(Tenant.id == tenant_uuid)
    )
    tenant = tenant_result.scalar_one_or_none()

    if not tenant or not tenant.schema_metadata:
        return {"compressed_schema": "", "token_estimate": 0}

    intelligence = get_schema_intelligence()
    processed = intelligence.process_schema(tenant.schema_metadata)

    compressed = processed["compressed_schema"]
    # Rough token estimate: ~4 chars per token
    token_estimate = len(compressed) // 4

    return {
        "compressed_schema": compressed,
        "token_estimate": token_estimate,
        "entity_count": processed["statistics"]["total_entities"],
        "relationship_count": processed["statistics"]["total_relationships"]
    }


@router.post("/overrides")
async def create_schema_override(
    request: SchemaOverrideRequest,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(require_any_role(["platform_admin", "consumer_admin", "tenant_admin"]))
):
    """
    Create a manual schema override.
    Allows admin to correct inferred entity labels, relationships, etc.
    """
    await set_tenant_context(db, current_user.tenant_id)

    tenant_uuid = uuid.UUID(current_user.tenant_id) if isinstance(current_user.tenant_id, str) else current_user.tenant_id
    user_uuid = uuid.UUID(current_user.user_id) if isinstance(current_user.user_id, str) else current_user.user_id
    entity_uuid = uuid.UUID(request.entity_or_attribute_id)

    override = SchemaOverride(
        tenant_id=tenant_uuid,
        entity_or_attribute_id=entity_uuid,
        override_type=request.override_type,
        override_definition_json=request.override_definition,
        created_by=user_uuid
    )

    db.add(override)
    await db.commit()
    await db.refresh(override)

    return {
        "id": str(override.id),
        "message": "Schema override created successfully"
    }
