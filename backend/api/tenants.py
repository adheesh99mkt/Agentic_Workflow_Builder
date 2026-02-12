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
from middleware.auth import get_current_user, require_role, require_any_role, TokenData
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
    db_config: Optional[dict] = None
    schema_metadata: Optional[dict] = None
    created_at: str
    updated_at: str
    
    class Config:
        from_attributes = True


# Endpoints
@router.post("/", response_model=TenantResponse, status_code=status.HTTP_201_CREATED)
async def create_tenant(
    tenant_data: TenantCreate,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(require_any_role(["platform_admin", "consumer_admin"]))
):
    ...
    # (Simplified for brevity, but I should keep the logic)
    # Check if slug exists
    result = await db.execute(
        select(Tenant).where(Tenant.slug == tenant_data.slug)
    )
    existing_tenant = result.scalar_one_or_none()
    
    if existing_tenant:
        raise HTTPException(status_code=400, detail="Tenant exists")
    
    encrypted_config = encrypt_credentials(tenant_data.db_config)
    
    new_tenant = Tenant(
        name=tenant_data.name,
        slug=tenant_data.slug,
        status=TenantStatus.active,
        db_type=tenant_data.db_type,
        db_config={"encrypted": encrypted_config},
        schema_metadata={"tables": {}},
        schema_version=0
    )
    
    db.add(new_tenant)
    await db.commit()
    await db.refresh(new_tenant)
    
    return new_tenant


async def get_tenant_by_id_or_slug(db: AsyncSession, identifier: str) -> Tenant:
    """Helper to find tenant by UUID or Slug"""
    try:
        tenant_uuid = uuid.UUID(identifier)
        result = await db.execute(select(Tenant).where(Tenant.id == tenant_uuid))
    except (ValueError, AttributeError):
        result = await db.execute(select(Tenant).where(Tenant.slug == identifier))
    
    tenant = result.scalar_one_or_none()
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant not found")
    return tenant


@router.get("/{tenant_id}", response_model=TenantResponse)
async def get_tenant(
    tenant_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """Get tenant by ID or Slug"""
    # Permission bypass for platform_admin
    is_platform_admin = "platform_admin" in current_user.roles
    
    tenant = await get_tenant_by_id_or_slug(db, tenant_id)
    
    if not is_platform_admin and str(tenant.id) != current_user.tenant_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
    
    # Decrypt config for UI display
    config = {}
    if tenant.db_config and "encrypted" in tenant.db_config:
        try:
            creds = decrypt_credentials(tenant.db_config["encrypted"])
            config = {
                "host": creds.get("host"),
                "port": creds.get("port"),
                "database": creds.get("database"),
                "username": creds.get("username"),
                "ssl_enabled": creds.get("ssl_enabled", False),
                "password": "••••••••"
            }
        except Exception:
            config = {"error": "Failed to decrypt"}

    return TenantResponse(
        id=tenant.id,
        name=tenant.name,
        slug=tenant.slug,
        status=tenant.status,
        db_type=tenant.db_type,
        schema_version=tenant.schema_version,
        db_config=config,
        schema_metadata=tenant.schema_metadata,
        created_at=tenant.created_at.isoformat(),
        updated_at=tenant.updated_at.isoformat()
    )


@router.patch("/{tenant_id}", response_model=TenantResponse)
async def update_tenant(
    tenant_id: str,
    tenant_data: TenantUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """Update tenant configuration"""
    is_platform_admin = "platform_admin" in current_user.roles
    tenant = await get_tenant_by_id_or_slug(db, tenant_id)
    
    is_tenant_admin = "tenant_admin" in current_user.roles and str(tenant.id) == current_user.tenant_id
    
    if not (is_platform_admin or is_tenant_admin):
        raise HTTPException(status_code=403, detail="Insufficient permissions")

    if tenant_data.name and is_platform_admin:
        tenant.name = tenant_data.name
    if tenant_data.status and is_platform_admin:
        tenant.status = tenant_data.status
        
    if tenant_data.db_config:
        new_config = tenant_data.db_config
        if new_config.get("password") == "••••••••" and tenant.db_config:
            old_creds = decrypt_credentials(tenant.db_config["encrypted"])
            new_config["password"] = old_creds["password"]
            
        encrypted_config = encrypt_credentials(new_config)
        tenant.db_config = {"encrypted": encrypted_config}
    
    await db.commit()
    return await get_tenant(str(tenant.id), db, current_user)


@router.get("/", response_model=list[TenantResponse])
async def list_tenants(
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(require_any_role(["platform_admin", "consumer_admin"]))
):
    """
    List tenants based on user role

    - platform_admin: Sees ALL tenants
    - consumer_admin: Sees only child tenants (where parent_tenant_id = consumer's tenant)
    """
    is_platform_admin = "platform_admin" in current_user.roles

    if is_platform_admin:
        # Platform admin sees ALL tenants
        result = await db.execute(select(Tenant))
        tenants = result.scalars().all()
    else:
        # Consumer admin sees only their child tenants
        if not current_user.tenant_id:
            return []  # No tenants if no tenant context

        result = await db.execute(
            select(Tenant).where(Tenant.parent_tenant_id == uuid.UUID(current_user.tenant_id))
        )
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
