"""
Schema API Router
Upload and manage tenant schema metadata
"""

from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel
import uuid
import datetime

from database import get_db, set_tenant_context
from models import Tenant, TenantSchemaVersion, User
from middleware.auth import get_current_user, require_any_role, TokenData
from services.encryption import decrypt_credentials
from services.introspection import db_introspector, IntrospectionError
from adapters.base import DBReaderConfig
import logging

logger = logging.getLogger(__name__)

router = APIRouter()


class SchemaUploadResponse(BaseModel):
    version: int
    tables_count: int
    uploaded_at: str


async def get_tenant_by_id_or_slug(db: AsyncSession, identifier: str) -> Tenant:
    """Helper to find tenant by UUID or Slug"""
    try:
        # Try UUID first
        tenant_uuid = uuid.UUID(identifier)
        result = await db.execute(select(Tenant).where(Tenant.id == tenant_uuid))
    except ValueError:
        # If not a UUID, try Slug
        result = await db.execute(select(Tenant).where(Tenant.slug == identifier))
    
    tenant = result.scalar_one_or_none()
    if not tenant:
        raise HTTPException(status_code=404, detail=f"Tenant '{identifier}' not found")
    return tenant


@router.post("/scan")
async def scan_db_schema(
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(require_any_role(["platform_admin", "consumer_admin", "tenant_admin"]))
):
    """
    Scan tenant database for schema metadata without saving
    """
    if not current_user.tenant_id:
        raise HTTPException(status_code=400, detail="Tenant context required")
    
    await set_tenant_context(db, current_user.tenant_id)
    tenant = await get_tenant_by_id_or_slug(db, current_user.tenant_id)
    
    if not tenant.db_config or "encrypted" not in tenant.db_config:
        raise HTTPException(status_code=400, detail="Database configuration missing")
        
    try:
        creds = decrypt_credentials(tenant.db_config["encrypted"])
        config = DBReaderConfig(
            host=creds["host"],
            port=creds["port"],
            database=creds["database"],
            username=creds["username"],
            password=creds["password"],
            ssl_enabled=creds.get("ssl_enabled", False)
        )
        schema_metadata = await db_introspector.introspect_postgres(config)
        return schema_metadata
    except IntrospectionError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Scan error: {e}")
        raise HTTPException(status_code=500, detail="Internal server error during scan")


@router.post("/introspect", response_model=SchemaUploadResponse)
async def introspect_db_schema(
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(require_any_role(["platform_admin", "consumer_admin", "tenant_admin"]))
):
    """
    Introspect AND save tenant database schema (Original automated flow)
    """
    if not current_user.tenant_id:
        raise HTTPException(status_code=400, detail="Tenant context required")
    
    await set_tenant_context(db, current_user.tenant_id)
    tenant = await get_tenant_by_id_or_slug(db, current_user.tenant_id)
    
    # 1. Introspect
    try:
        creds = decrypt_credentials(tenant.db_config["encrypted"])
        config = DBReaderConfig(
            host=creds["host"],
            port=creds["port"],
            database=creds["database"],
            username=creds["username"],
            password=creds["password"],
            ssl_enabled=creds.get("ssl_enabled", False)
        )
        schema_metadata = await db_introspector.introspect_postgres(config)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

    # 2. Update Records
    try:
        user_id = uuid.UUID(current_user.user_id) if isinstance(current_user.user_id, str) else current_user.user_id
        user_result = await db.execute(select(User).where(User.keycloak_id == user_id))
        user = user_result.scalar_one()
    except Exception:
        user_result = await db.execute(select(User).where(User.tenant_id == tenant.id))
        user = user_result.scalars().first()
    
    new_version = tenant.schema_version + 1
    tenant.schema_metadata = schema_metadata
    tenant.schema_version = new_version
    
    schema_version = TenantSchemaVersion(
        tenant_id=tenant.id,
        version=new_version,
        schema_metadata=schema_metadata,
        uploaded_by=user.id if user else None,
        upload_source="introspection",
        validation_status="valid",
        is_active=True
    )
    
    db.add(schema_version)
    await db.commit()
    
    return SchemaUploadResponse(
        version=new_version,
        tables_count=len(schema_metadata["tables"]),
        uploaded_at=datetime.datetime.now().isoformat()
    )


@router.get("/current")
async def get_current_schema(
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """Get current schema metadata"""
    
    if not current_user.tenant_id:
        return {"version": 0, "schema_metadata": {"tables": {}}}
    
    # Platform admin access bypass
    # We allow slugs or UUIDs here
    tenant = await get_tenant_by_id_or_slug(db, current_user.tenant_id)
    
    return {
        "version": tenant.schema_version,
        "schema_metadata": tenant.schema_metadata
    }

class ManualSchemaUpdate(BaseModel):
    schema_metadata: dict

@router.post("/manual", response_model=SchemaUploadResponse)
async def manual_schema_update(
    request: ManualSchemaUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(require_any_role(["platform_admin", "consumer_admin", "tenant_admin"]))
):
    """
    Manually update tenant schema metadata (JSON paste)
    """
    if not current_user.tenant_id:
        raise HTTPException(status_code=400, detail="Tenant context required")
    
    await set_tenant_context(db, current_user.tenant_id)
    tenant = await get_tenant_by_id_or_slug(db, current_user.tenant_id)
    
    # Validation: Ensure it has 'tables' key
    if "tables" not in request.schema_metadata:
         raise HTTPException(status_code=400, detail="Invalid schema format. Must contain 'tables' root key.")

    # Get user for auditing
    try:
        user_id = uuid.UUID(current_user.user_id) if isinstance(current_user.user_id, str) else current_user.user_id
        user_result = await db.execute(select(User).where(User.keycloak_id == user_id))
        user = user_result.scalar_one()
    except Exception:
        user_result = await db.execute(select(User).where(User.tenant_id == tenant.id))
        user = user_result.scalars().first()
    
    new_version = tenant.schema_version + 1
    tenant.schema_metadata = request.schema_metadata
    tenant.schema_version = new_version
    
    schema_version = TenantSchemaVersion(
        tenant_id=tenant.id,
        version=new_version,
        schema_metadata=request.schema_metadata,
        uploaded_by=user.id if user else None,
        upload_source="manual_upload",
        validation_status="valid",
        is_active=True
    )
    
    db.add(schema_version)
    await db.commit()
    
    return SchemaUploadResponse(
        version=new_version,
        tables_count=len(request.schema_metadata["tables"]),
        uploaded_at=datetime.datetime.now().isoformat()
    )
