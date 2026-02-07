"""
Tenants API Router
Manage tenant lifecycle and configuration
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel, Field
from typing import Optional
import uuid

from database import get_db
from models import Tenant, TenantStatus, DBType
from middleware.auth import get_current_user, require_role, TokenData
from services.encryption import encrypt_credentials, decrypt_credentials
import logging

logger = logging.getLogger(__name__)

router = APIRouter()


# Pydantic schemas
class TenantCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    slug: str = Field(..., min_length=1, max_length=100, pattern=r'^[a-z0-9-]+$')
    db_type: DBType
    db_config: dict  # Will be encrypted before storage


class TenantUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    status: Optional[TenantStatus] = None
    db_config: Optional[dict] = None


class TenantResponse(BaseModel):
    id: uuid.UUID
    name: str
    slug: str
    status: TenantStatus
    db_type: DBType
    schema_version: int
    created_at: str
    updated_at: str
    
    class Config:
        from_attributes = True


# Endpoints
@router.post("/", response_model=TenantResponse, status_code=status.HTTP_201_CREATED)
async def create_tenant(
    tenant_data: TenantCreate,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(require_role("platform_admin"))
):
    """
    Create a new tenant
    
    Requires: platform_admin role
    
    Steps:
    1. Validate slug uniqueness
    2. Encrypt db_config
    3. Create tenant in database
    4. Create tenant group in Keycloak (TODO)
    5. Return tenant
    """
    # Check if slug exists
    result = await db.execute(
        select(Tenant).where(Tenant.slug == tenant_data.slug)
    )
    existing_tenant = result.scalar_one_or_none()
    
    if existing_tenant:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Tenant with slug '{tenant_data.slug}' already exists"
        )
    
    # Encrypt db_config before storage
    encrypted_config = encrypt_credentials(tenant_data.db_config)
    
    # Create tenant
    new_tenant = Tenant(
        name=tenant_data.name,
        slug=tenant_data.slug,
        status=TenantStatus.ACTIVE,
        db_type=tenant_data.db_type,
        db_config={"encrypted": encrypted_config},
        schema_metadata={"tables": []},
        schema_version=1
    )
    
    db.add(new_tenant)
    await db.commit()
    await db.refresh(new_tenant)
    
    logger.info(f"Created tenant: {new_tenant.slug} ({new_tenant.id})")
    
    # TODO: Create Keycloak group: tenant_<slug>
    # TODO: Set group attributes: tenant_id, tenant_status
    
    return TenantResponse(
        id=new_tenant.id,
        name=new_tenant.name,
        slug=new_tenant.slug,
        status=new_tenant.status,
        db_type=new_tenant.db_type,
        schema_version=new_tenant.schema_version,
        created_at=new_tenant.created_at.isoformat(),
        updated_at=new_tenant.updated_at.isoformat()
    )


@router.get("/{tenant_id}", response_model=TenantResponse)
async def get_tenant(
    tenant_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """
    Get tenant by ID
    
    Users can only access their own tenant
    Platform admins can access any tenant
    """
    # Check authorization
    if "platform_admin" not in current_user.roles:
        if str(tenant_id) != current_user.tenant_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
    
    result = await db.execute(
        select(Tenant).where(Tenant.id == tenant_id)
    )
    tenant = result.scalar_one_or_none()
    
    if not tenant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tenant not found"
        )
    
    return TenantResponse(
        id=tenant.id,
        name=tenant.name,
        slug=tenant.slug,
        status=tenant.status,
        db_type=tenant.db_type,
        schema_version=tenant.schema_version,
        created_at=tenant.created_at.isoformat(),
        updated_at=tenant.updated_at.isoformat()
    )


@router.patch("/{tenant_id}", response_model=TenantResponse)
async def update_tenant(
    tenant_id: uuid.UUID,
    tenant_data: TenantUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(require_role("platform_admin"))
):
    """
    Update tenant
    
    Requires: platform_admin role
    """
    result = await db.execute(
        select(Tenant).where(Tenant.id == tenant_id)
    )
    tenant = result.scalar_one_or_none()
    
    if not tenant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tenant not found"
        )
    
    # Update fields
    if tenant_data.name:
        tenant.name = tenant_data.name
    if tenant_data.status:
        tenant.status = tenant_data.status
    if tenant_data.db_config:
        # Encrypt before storage
        encrypted_config = encrypt_credentials(tenant_data.db_config)
        tenant.db_config = {"encrypted": encrypted_config}
    
    await db.commit()
    await db.refresh(tenant)
    
    logger.info(f"Updated tenant: {tenant.slug}")
    
    return TenantResponse(
        id=tenant.id,
        name=tenant.name,
        slug=tenant.slug,
        status=tenant.status,
        db_type=tenant.db_type,
        schema_version=tenant.schema_version,
        created_at=tenant.created_at.isoformat(),
        updated_at=tenant.updated_at.isoformat()
    )


@router.get("/", response_model=list[TenantResponse])
async def list_tenants(
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(require_role("platform_admin"))
):
    """
    List all tenants
    
    Requires: platform_admin role
    """
    result = await db.execute(select(Tenant))
    tenants = result.scalars().all()
    
    return [
        TenantResponse(
            id=t.id,
            name=t.name,
            slug=t.slug,
            status=t.status,
            db_type=t.db_type,
            schema_version=t.schema_version,
            created_at=t.created_at.isoformat(),
            updated_at=t.updated_at.isoformat()
        )
        for t in tenants
    ]
