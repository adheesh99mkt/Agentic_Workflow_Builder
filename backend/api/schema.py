"""
Schema API Router
Upload and manage tenant schema metadata
"""

from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel
import uuid

from database import get_db, set_tenant_context
from models import Tenant, TenantSchemaVersion, User
from middleware.auth import get_current_user, require_any_role, TokenData
from services.schema_validator import schema_validator, SchemaValidationError
import logging

logger = logging.getLogger(__name__)

router = APIRouter()


class SchemaUploadResponse(BaseModel):
    version: int
    tables_count: int
    uploaded_at: str


@router.post("/upload", response_model=SchemaUploadResponse)
async def upload_schema(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(require_any_role(["platform_admin", "tenant_admin"]))
):
    """
    Upload schema CSV file
    
    Validates CSV and stores normalized schema metadata
    """
    await set_tenant_context(db, current_user.tenant_id)
    
    # Validate file type
    if not file.filename.endswith('.csv'):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File must be a CSV"
        )
    
    # Read file content
    content = await file.read()
    csv_content = content.decode('utf-8')
    
    # Validate schema
    try:
        schema_metadata = schema_validator.validate_csv(csv_content)
    except SchemaValidationError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    
    # Get tenant
    result = await db.execute(
        select(Tenant).where(Tenant.id == uuid.UUID(current_user.tenant_id))
    )
    tenant = result.scalar_one()
    
    # Get user
    user_result = await db.execute(
        select(User).where(User.keycloak_id == current_user.user_id)
    )
    user = user_result.scalar_one()
    
    # Increment version
    new_version = tenant.schema_version + 1
    
    # Update tenant schema
    tenant.schema_metadata = schema_metadata.dict()
    tenant.schema_version = new_version
    
    # Create schema version record
    schema_version = TenantSchemaVersion(
        tenant_id=tenant.id,
        version=new_version,
        schema_metadata=schema_metadata.dict(),
        uploaded_by=user.id
    )
    
    db.add(schema_version)
    await db.commit()
    
    logger.info(f"Uploaded schema v{new_version} for tenant {tenant.slug}")
    
    return SchemaUploadResponse(
        version=new_version,
        tables_count=len(schema_metadata.tables),
        uploaded_at=schema_version.uploaded_at.isoformat()
    )


@router.get("/current")
async def get_current_schema(
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """Get current schema metadata"""
    
    await set_tenant_context(db, current_user.tenant_id)
    
    result = await db.execute(
        select(Tenant).where(Tenant.id == uuid.UUID(current_user.tenant_id))
    )
    tenant = result.scalar_one()
    
    return {
        "version": tenant.schema_version,
        "schema_metadata": tenant.schema_metadata
    }


@router.get("/template")
async def download_template():
    """Download schema template CSV"""
    
    from fastapi.responses import FileResponse
    import os
    
    template_path = os.path.join(
        os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
        "schema_template_v1.csv"
    )
    
    if not os.path.exists(template_path):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Template file not found"
        )
    
    return FileResponse(
        template_path,
        media_type="text/csv",
        filename="schema_template_v1.csv"
    )
