"""
Workspaces API Router
Manage workspace lifecycle and configuration
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, text
from pydantic import BaseModel, Field
from typing import Optional
import uuid

from backend.database import get_db
from backend.models import Workspace, WorkspaceStatus, DBType
from backend.middleware.auth import get_current_user, require_role, require_any_role, TokenData
from backend.services.developer.encryption import encrypt_credentials, decrypt_credentials
import logging

logger = logging.getLogger(__name__)

workspaces_router = APIRouter(prefix='/workspaces', tags=['workspaces'])


# Pydantic schemas
class WorkspaceCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    slug: str = Field(..., min_length=1, max_length=100, pattern=r'^[a-z0-9-]+$')
    db_type: DBType
    db_config: dict  # Will be encrypted before storage


class WorkspaceUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    status: Optional[WorkspaceStatus] = None
    db_config: Optional[dict] = None


class WorkspaceResponse(BaseModel):
    id: uuid.UUID
    name: str
    slug: str
    status: WorkspaceStatus
    db_type: DBType
    schema_version: int
    db_config: Optional[dict] = None
    schema_metadata: Optional[dict] = None
    created_at: str
    updated_at: str
    
    class Config:
        from_attributes = True


# Endpoints
@workspaces_router.post("/", response_model=WorkspaceResponse, status_code=status.HTTP_201_CREATED)
async def create_workspace(
    workspace_data: WorkspaceCreate,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(require_any_role(["platform_admin", "consumer_admin"]))
):
    ...
    # (Simplified for brevity, but I should keep the logic)
    # Check if slug exists
    result = await db.execute(
        select(Workspace).where(Workspace.slug == workspace_data.slug)
    )
    existing_workspace = result.scalar_one_or_none()
    
    if existing_workspace:
        raise HTTPException(status_code=400, detail="Workspace exists")
    
    encrypted_config = encrypt_credentials(workspace_data.db_config)
    
    new_workspace = Workspace(
        name=workspace_data.name,
        slug=workspace_data.slug,
        status=WorkspaceStatus.active,
        db_type=workspace_data.db_type,
        db_config={"encrypted": encrypted_config},
        schema_metadata={"tables": {}},
        schema_version=0
    )
    
    db.add(new_workspace)
    await db.commit()
    await db.refresh(new_workspace)
    
    return new_workspace


async def get_workspace_by_id_or_slug(db: AsyncSession, identifier: str) -> Workspace:
    """Helper to find workspace by UUID or Slug"""
    try:
        workspace_uuid = uuid.UUID(identifier)
        result = await db.execute(select(Workspace).where(Workspace.id == workspace_uuid))
    except (ValueError, AttributeError):
        result = await db.execute(select(Workspace).where(Workspace.slug == identifier))
    
    workspace = result.scalar_one_or_none()
    if not workspace:
        raise HTTPException(status_code=404, detail="Workspace not found")
    return workspace


@workspaces_router.get("/{workspace_id}", response_model=WorkspaceResponse)
async def get_workspace(
    workspace_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """Get workspace by ID or Slug"""
    # Permission bypass for platform_admin
    is_platform_admin = "platform_admin" in current_user.roles
    
    workspace = await get_workspace_by_id_or_slug(db, workspace_id)
    
    if not is_platform_admin and str(workspace.id) != current_user.workspace_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
    
    # Decrypt config for UI display
    config = {}
    if workspace.db_config and "encrypted" in workspace.db_config:
        try:
            creds = decrypt_credentials(workspace.db_config["encrypted"])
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

    return WorkspaceResponse(
        id=workspace.id,
        name=workspace.name,
        slug=workspace.slug,
        status=workspace.status,
        db_type=workspace.db_type,
        schema_version=workspace.schema_version,
        db_config=config,
        schema_metadata=workspace.schema_metadata,
        created_at=workspace.created_at.isoformat(),
        updated_at=workspace.updated_at.isoformat()
    )


@workspaces_router.patch("/{workspace_id}", response_model=WorkspaceResponse)
async def update_workspace(
    workspace_id: str,
    workspace_data: WorkspaceUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """Update workspace configuration"""
    from backend.models import User as UserModel

    is_platform_admin = "platform_admin" in current_user.roles
    workspace = await get_workspace_by_id_or_slug(db, workspace_id)

    # Check JWT-based ownership first (X-Workspace-ID header)
    own_workspace = bool(current_user.workspace_id) and str(workspace.id) == current_user.workspace_id
    is_workspace_admin = (
        ("workspace_admin" in current_user.roles or "consumer_admin" in current_user.roles)
        and own_workspace
    )

    # DB fallback: header may be missing — look up the user's workspace directly
    if not is_platform_admin and not is_workspace_admin and current_user.user_id:
        db_user_result = await db.execute(
            select(UserModel).where(UserModel.keycloak_id == uuid.UUID(current_user.user_id))
        )
        db_user = db_user_result.scalar_one_or_none()
        if db_user and db_user.workspace_id and str(db_user.workspace_id) == str(workspace.id):
            admin_roles = {"consumer_admin", "workspace_admin", "platform_admin"}
            if db_user.auth_role and db_user.auth_role.value in admin_roles:
                is_workspace_admin = True

    if not (is_platform_admin or is_workspace_admin):
        raise HTTPException(status_code=403, detail="Insufficient permissions")

    if workspace_data.name and is_platform_admin:
        workspace.name = workspace_data.name
    if workspace_data.status and is_platform_admin:
        workspace.status = workspace_data.status
        
    if workspace_data.db_config:
        new_config = workspace_data.db_config
        if new_config.get("password") == "••••••••" and workspace.db_config:
            old_creds = decrypt_credentials(workspace.db_config["encrypted"])
            new_config["password"] = old_creds["password"]
            
        encrypted_config = encrypt_credentials(new_config)
        workspace.db_config = {"encrypted": encrypted_config}
    
    await db.commit()
    return await get_workspace(str(workspace.id), db, current_user)


@workspaces_router.get("/public", response_model=list[WorkspaceResponse])
async def list_workspaces_public(
    db: AsyncSession = Depends(get_db)
):
    """
    Public endpoint to list active workspaces for signup purposes
    No authentication required
    """
    result = await db.execute(
        select(Workspace).where(Workspace.status == WorkspaceStatus.active)
    )
    workspaces = result.scalars().all()
    
    return [
        WorkspaceResponse(
            id=t.id,
            name=t.name,
            slug=t.slug,
            status=t.status,
            db_type=t.db_type,
            schema_version=t.schema_version,
            created_at=t.created_at.isoformat(),
            updated_at=t.updated_at.isoformat()
        )
        for t in workspaces
    ]


@workspaces_router.get("/", response_model=list[WorkspaceResponse])
async def list_workspaces(
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(require_any_role(["platform_admin", "consumer_admin"]))
):
    """
    List workspaces based on user role

    - platform_admin: Sees ALL workspaces
    - consumer_admin: Sees only child workspaces (where parent_workspace_id = consumer's workspace)
    """
    is_platform_admin = "platform_admin" in current_user.roles

    if is_platform_admin:
        # Platform admin sees ALL workspaces
        result = await db.execute(select(Workspace))
        workspaces = result.scalars().all()
    else:
        # Consumer admin sees only their child workspaces
        if not current_user.workspace_id:
            return []  # No workspaces if no workspace context

        result = await db.execute(
            select(Workspace).where(Workspace.parent_workspace_id == uuid.UUID(current_user.workspace_id))
        )
        workspaces = result.scalars().all()

    return [
        WorkspaceResponse(
            id=t.id,
            name=t.name,
            slug=t.slug,
            status=t.status,
            db_type=t.db_type,
            schema_version=t.schema_version,
            created_at=t.created_at.isoformat(),
            updated_at=t.updated_at.isoformat()
        )
        for t in workspaces
    ]
