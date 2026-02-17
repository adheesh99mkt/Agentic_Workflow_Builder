"""
Schema API Router
Upload and manage workspace schema metadata
"""

from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel
import uuid
import datetime

from backend.database import get_db, set_workspace_context
from backend.models import Workspace, WorkspaceSchemaVersion, User
from backend.middleware.auth import get_current_user, require_any_role, require_any_permission, TokenData
from backend.services.developer.encryption import decrypt_credentials
from backend.services.developer.introspection import introspection_service, IntrospectionError
from backend.adapters.base import DBReaderConfig
import logging

logger = logging.getLogger(__name__)

schema_router = APIRouter(prefix="/schema", tags=["schema"])


class SchemaUploadResponse(BaseModel):
    version: int
    tables_count: int
    uploaded_at: str


async def get_workspace_by_id_or_slug(db: AsyncSession, identifier: str) -> Workspace:
    """Helper to find workspace by UUID or Slug"""
    try:
        # Try UUID first
        workspace_uuid = uuid.UUID(identifier)
        result = await db.execute(select(Workspace).where(Workspace.id == workspace_uuid))
    except ValueError:
        # If not a UUID, try Slug
        result = await db.execute(select(Workspace).where(Workspace.slug == identifier))
    
    workspace = result.scalar_one_or_none()
    if not workspace:
        raise HTTPException(status_code=404, detail=f"Workspace '{identifier}' not found")
    return workspace


@schema_router.post("/scan")
async def scan_db_schema(
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(require_any_role(["platform_admin", "consumer_admin", "workspace_admin"]))
):
    """
    Scan workspace database for schema metadata without saving
    """
    if not current_user.workspace_id:
        raise HTTPException(status_code=400, detail="Workspace context required")
    
    await set_workspace_context(db, current_user.workspace_id)
    workspace = await get_workspace_by_id_or_slug(db, current_user.workspace_id)
    
    if not workspace.db_config or "encrypted" not in workspace.db_config:
        raise HTTPException(status_code=400, detail="Database configuration missing")
        
    try:
        creds = decrypt_credentials(workspace.db_config["encrypted"])
        config = DBReaderConfig(
            host=creds["host"],
            port=creds["port"],
            database=creds["database"],
            username=creds["username"],
            password=creds["password"],
            ssl_enabled=creds.get("ssl_enabled", False)
        )
        schema_metadata = await introspection_service.introspect_postgres(config)
        return schema_metadata
    except IntrospectionError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Scan error: {e}")
        raise HTTPException(status_code=500, detail="Internal server error during scan")


@schema_router.post("/introspect", response_model=SchemaUploadResponse)
async def introspect_db_schema(
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(require_any_role(["platform_admin", "consumer_admin", "workspace_admin"]))
):
    """
    Introspect AND save workspace database schema (Original automated flow)
    """
    if not current_user.workspace_id:
        raise HTTPException(status_code=400, detail="Workspace context required")
    
    await set_workspace_context(db, current_user.workspace_id)
    workspace = await get_workspace_by_id_or_slug(db, current_user.workspace_id)
    
    # 1. Introspect
    try:
        creds = decrypt_credentials(workspace.db_config["encrypted"])
        config = DBReaderConfig(
            host=creds["host"],
            port=creds["port"],
            database=creds["database"],
            username=creds["username"],
            password=creds["password"],
            ssl_enabled=creds.get("ssl_enabled", False)
        )
        schema_metadata = await introspection_service.introspect_postgres(config)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

    # 2. Update Records
    try:
        user_id = uuid.UUID(current_user.user_id) if isinstance(current_user.user_id, str) else current_user.user_id
        user_result = await db.execute(select(User).where(User.keycloak_id == user_id))
        user = user_result.scalar_one()
    except Exception:
        user_result = await db.execute(select(User).where(User.workspace_id == workspace.id))
        user = user_result.scalars().first()
    
    new_version = workspace.schema_version + 1
    workspace.schema_metadata = schema_metadata
    workspace.schema_version = new_version
    
    schema_version = WorkspaceSchemaVersion(
        workspace_id=workspace.id,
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


@schema_router.get("/current")
async def get_current_schema(
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """Get current schema metadata"""
    
    if not current_user.workspace_id:
        return {"version": 0, "schema_metadata": {"tables": {}}}
    
    # Platform admin access bypass
    # We allow slugs or UUIDs here
    workspace = await get_workspace_by_id_or_slug(db, current_user.workspace_id)
    
    return {
        "version": workspace.schema_version,
        "schema_metadata": workspace.schema_metadata
    }

class ManualSchemaUpdate(BaseModel):
    schema_metadata: dict

@schema_router.post("/manual", response_model=SchemaUploadResponse)
async def manual_schema_update(
    request: ManualSchemaUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(require_any_role(["platform_admin", "consumer_admin", "workspace_admin"]))
):
    """
    Manually update workspace schema metadata (JSON paste)
    """
    if not current_user.workspace_id:
        raise HTTPException(status_code=400, detail="Workspace context required")
    
    await set_workspace_context(db, current_user.workspace_id)
    workspace = await get_workspace_by_id_or_slug(db, current_user.workspace_id)
    
    # Validation: Ensure it has 'tables' key
    if "tables" not in request.schema_metadata:
         raise HTTPException(status_code=400, detail="Invalid schema format. Must contain 'tables' root key.")

    # Get user for auditing
    try:
        user_id = uuid.UUID(current_user.user_id) if isinstance(current_user.user_id, str) else current_user.user_id
        user_result = await db.execute(select(User).where(User.keycloak_id == user_id))
        user = user_result.scalar_one()
    except Exception:
        user_result = await db.execute(select(User).where(User.workspace_id == workspace.id))
        user = user_result.scalars().first()
    
    new_version = workspace.schema_version + 1
    workspace.schema_metadata = request.schema_metadata
    workspace.schema_version = new_version
    
    schema_version = WorkspaceSchemaVersion(
        workspace_id=workspace.id,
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
