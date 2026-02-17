"""
Consumers API Router
Manage consumer workspace (B2B customers) and their workspaces

Platform Admin Only - Consumer lifecycle management
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, text, func
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
import uuid

from backend.database import get_db
from backend.models import Workspace, WorkspaceStatus, DBType
from backend.middleware.auth import require_role, TokenData
from backend.services.developer.encryption import encrypt_credentials, decrypt_credentials
import logging

logger = logging.getLogger(__name__)

consumers_router = APIRouter(prefix='/consumers', tags=['consumers'])


# ============================================================
# Pydantic Schemas
# ============================================================

class WorkspaceConfigSchema(BaseModel):
    """Consumer workspace configuration"""
    db_type_allowed: List[str] = Field(default=["postgresql", "mysql", "mssql"])
    db_type_default: str = Field(default="postgresql")
    naming_pattern: str = Field(default="^[a-z0-9-]{3,50}$")
    naming_prefix: str = Field(default="")
    naming_suffix: str = Field(default="")
    allowed_domains: List[str] = Field(default=["general"])
    allowed_templates: List[str] = Field(default=[])
    max_workspaces: int = Field(default=100, ge=1)
    auto_inherit_db_config: bool = Field(default=True)

    class Config:
        from_attributes = True


class ConsumerCreate(BaseModel):
    """Create consumer request"""
    name: str = Field(..., min_length=1, max_length=255)
    slug: str = Field(..., min_length=1, max_length=100, pattern=r'^[a-z0-9-]+$')
    db_type: DBType
    db_config: dict  # Database connection config (will be encrypted)
    workspace_config: Optional[WorkspaceConfigSchema] = None

    class Config:
        from_attributes = True


class ConsumerUpdate(BaseModel):
    """Update consumer request"""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    status: Optional[WorkspaceStatus] = None
    db_config: Optional[dict] = None

    class Config:
        from_attributes = True


class WorkspaceConfigUpdate(BaseModel):
    """Update workspace configuration"""
    workspace_config: WorkspaceConfigSchema

    class Config:
        from_attributes = True


class WorkspaceSummary(BaseModel):
    """Workspace summary for consumer detail"""
    id: uuid.UUID
    name: str
    slug: str
    status: WorkspaceStatus
    db_type: DBType
    created_at: str

    class Config:
        from_attributes = True


class ConsumerResponse(BaseModel):
    """Consumer response with metrics"""
    id: uuid.UUID
    name: str
    slug: str
    status: WorkspaceStatus
    db_type: DBType
    workspace_count: int
    max_workspaces: int
    workspace_config: dict
    db_config: Optional[dict] = None
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True


class ConsumerDetailResponse(BaseModel):
    """Consumer detail with workspaces"""
    id: uuid.UUID
    name: str
    slug: str
    status: WorkspaceStatus
    db_type: DBType
    workspace_config: dict
    db_config: Optional[dict] = None
    workspaces: List[WorkspaceSummary]
    workspace_count: int
    max_workspaces: int
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True


# ============================================================
# Endpoints
# ============================================================

@consumers_router.get("/", response_model=List[ConsumerResponse])
async def list_consumers(
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(require_role("platform_admin"))
):
    """
    List all consumer workspaces with metrics

    Platform Admin Only
    Returns consumers (parent_workspace_id IS NULL) with workspace counts and usage
    """
    try:
        # Query consumer_workspace_overview view created in migration 003
        query = text("""
            SELECT
                consumer_id AS id,
                consumer_name AS name,
                consumer_slug AS slug,
                consumer_db_type AS db_type,
                workspace_config,
                workspace_count,
                consumer_created_at AS created_at
            FROM consumer_workspace_overview
            ORDER BY consumer_created_at DESC
        """) #this will fail no such table , take directly from workspace table and left join with count of workspaces, we can remove this view after testing and verification of this query

        result = await db.execute(query)
        rows = result.mappings().all()

        consumers = []
        for row in rows:
            # Get workspace status and updated_at from workspace table
            workspace_result = await db.execute(
                select(Workspace).where(Workspace.id == row["id"])
            )
            workspace = workspace_result.scalar_one_or_none()

            if not workspace:
                continue

            workspace_config = row.get("workspace_config") or {}
            max_workspaces = workspace_config.get("max_workspaces", 100)

            consumers.append(ConsumerResponse(
                id=row["id"],
                name=row["name"],
                slug=row["slug"],
                status=workspace.status,
                db_type=row["db_type"],
                workspace_count=row.get("workspace_count", 0),
                max_workspaces=max_workspaces,
                workspace_config=workspace_config,
                created_at=row["created_at"].isoformat(),
                updated_at=workspace.updated_at.isoformat()
            ))

        logger.info(f"Listed {len(consumers)} consumers for platform_admin")
        return consumers

    except Exception as e:
        logger.error(f"Error listing consumers: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list consumers: {str(e)}"
        )


@consumers_router.get("/{consumer_id}", response_model=ConsumerDetailResponse)
async def get_consumer(
    consumer_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(require_role("platform_admin"))
):
    """
    Get consumer details with workspaces

    Platform Admin Only
    Returns consumer information and all child workspaces
    """
    try:
        # Parse consumer_id
        try:
            consumer_uuid = uuid.UUID(consumer_id)
        except ValueError:
            # Try by slug
            result = await db.execute(
                select(Workspace).where(Workspace.slug == consumer_id, Workspace.parent_workspace_id.is_(None))
            )
            consumer = result.scalar_one_or_none()
            if not consumer:
                raise HTTPException(status_code=404, detail="Consumer not found")
            consumer_uuid = consumer.id

        # Get consumer
        result = await db.execute(
            select(Workspace).where(Workspace.id == consumer_uuid, Workspace.parent_workspace_id.is_(None))
        )
        consumer = result.scalar_one_or_none()

        if not consumer:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Consumer not found"
            )

        # Get all workspaces under this consumer
        workspaces_result = await db.execute(
            select(Workspace).where(Workspace.parent_workspace_id == consumer.id).order_by(Workspace.created_at.desc())
        )
        workspaces = workspaces_result.scalars().all()

        # Decrypt db_config for display
        db_config_display = {}
        if consumer.db_config and "encrypted" in consumer.db_config:
            try:
                creds = decrypt_credentials(consumer.db_config["encrypted"])
                db_config_display = {
                    "host": creds.get("host"),
                    "port": creds.get("port"),
                    "database": creds.get("database"),
                    "username": creds.get("username"),
                    "ssl_enabled": creds.get("ssl_enabled", False),
                    "password": "••••••••"  # Masked
                }
            except Exception as e:
                logger.error(f"Failed to decrypt db_config: {e}")
                db_config_display = {"error": "Failed to decrypt"}

        workspace_config = consumer.workspace_config or {}
        max_workspaces = workspace_config.get("max_workspaces", 100)

        return ConsumerDetailResponse(
            id=consumer.id,
            name=consumer.name,
            slug=consumer.slug,
            status=consumer.status,
            db_type=consumer.db_type,
            workspace_config=workspace_config,
            db_config=db_config_display,
            workspaces=[
                WorkspaceSummary(
                    id=w.id,
                    name=w.name,
                    slug=w.slug,
                    status=w.status,
                    db_type=w.db_type,
                    created_at=w.created_at.isoformat()
                )
                for w in workspaces
            ],
            workspace_count=len(workspaces),
            max_workspaces=max_workspaces,
            created_at=consumer.created_at.isoformat(),
            updated_at=consumer.updated_at.isoformat()
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting consumer {consumer_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get consumer: {str(e)}"
        )


@consumers_router.post("/", response_model=ConsumerResponse, status_code=status.HTTP_201_CREATED)
async def create_consumer(
    consumer_data: ConsumerCreate,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(require_role("platform_admin"))
):
    """
    Create a new consumer workspace

    Platform Admin Only
    Creates a consumer (B2B customer) that can own multiple workspaces
    """
    try:
        # Check if slug already exists
        existing = await db.execute(
            select(Workspace).where(Workspace.slug == consumer_data.slug)
        )
        if existing.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Consumer with slug '{consumer_data.slug}' already exists"
            )

        # Encrypt database credentials
        encrypted_config = encrypt_credentials(consumer_data.db_config)

        # Prepare workspace_config
        workspace_config = {}
        if consumer_data.workspace_config:
            workspace_config = consumer_data.workspace_config.model_dump()
        else:
            # Default workspace config
            workspace_config = {
                "db_type_allowed": ["postgresql", "mysql", "mssql"],
                "db_type_default": "postgresql",
                "naming_pattern": "^[a-z0-9-]{3,50}$",
                "naming_prefix": "",
                "naming_suffix": "",
                "allowed_domains": ["general"],
                "allowed_templates": [],
                "max_workspaces": 100,
                "auto_inherit_db_config": True
            }

        # Create consumer workspace
        new_consumer = Workspace(
            name=consumer_data.name,
            organisation_name=consumer_data.name, # Set organisation_name same as name for consumer
            slug=consumer_data.slug,
            status=WorkspaceStatus.active,
            db_type=consumer_data.db_type,
            db_config={"encrypted": encrypted_config},
            schema_metadata={"tables": {}},
            schema_version=0,
            parent_workspace_id=None,  # NULL = consumer
            is_consumer=True,
            workspace_config=workspace_config
        )

        db.add(new_consumer)
        await db.commit()
        await db.refresh(new_consumer)

        logger.info(f"Created consumer: {new_consumer.slug} (ID: {new_consumer.id})")

        return ConsumerResponse(
            id=new_consumer.id,
            name=new_consumer.name,
            organisation_name=new_consumer.organisation_name,
            slug=new_consumer.slug,
            status=new_consumer.status,
            db_type=new_consumer.db_type,
            workspace_count=0,
            max_workspaces=workspace_config.get("max_workspaces", 100),
            workspace_config=workspace_config,
            created_at=new_consumer.created_at.isoformat(),
            updated_at=new_consumer.updated_at.isoformat()
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating consumer: {e}")
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create consumer: {str(e)}"
        )


@consumers_router.put("/{consumer_id}/workspace-config", response_model=ConsumerResponse)
async def update_workspace_config(
    consumer_id: str,
    config_update: WorkspaceConfigUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(require_role("platform_admin"))
):
    """
    Update consumer workspace configuration

    Platform Admin Only
    Updates naming patterns, allowed db types, template access, etc.
    """
    try:
        # Get consumer
        try:
            consumer_uuid = uuid.UUID(consumer_id)
        except ValueError:
            result = await db.execute(
                select(Workspace).where(Workspace.slug == consumer_id, Workspace.parent_workspace_id.is_(None))
            )
            consumer = result.scalar_one_or_none()
            if not consumer:
                raise HTTPException(status_code=404, detail="Consumer not found")
            consumer_uuid = consumer.id

        result = await db.execute(
            select(Workspace).where(Workspace.id == consumer_uuid, Workspace.parent_workspace_id.is_(None))
        )
        consumer = result.scalar_one_or_none()

        if not consumer:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Consumer not found"
            )

        # Update workspace_config
        consumer.workspace_config = config_update.workspace_config.model_dump()

        await db.commit()
        await db.refresh(consumer)

        # Get workspace count
        count_result = await db.execute(
            select(func.count(Workspace.id)).where(Workspace.parent_workspace_id == consumer.id)
        )
        workspace_count = count_result.scalar() or 0

        logger.info(f"Updated workspace config for consumer: {consumer.slug}")

        return ConsumerResponse(
            id=consumer.id,
            name=consumer.name,
            slug=consumer.slug,
            status=consumer.status,
            db_type=consumer.db_type,
            workspace_count=workspace_count,
            max_workspaces=consumer.workspace_config.get("max_workspaces", 100),
            workspace_config=consumer.workspace_config,
            created_at=consumer.created_at.isoformat(),
            updated_at=consumer.updated_at.isoformat()
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating workspace config: {e}")
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update workspace config: {str(e)}"
        )


@consumers_router.get("/{consumer_id}/workspaces", response_model=List[WorkspaceSummary])
async def list_consumer_workspaces(
    consumer_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(require_role("platform_admin"))
):
    """
    List all workspaces under a consumer

    Platform Admin Only
    Returns all child workspaces for a consumer
    """
    try:
        # Get consumer
        try:
            consumer_uuid = uuid.UUID(consumer_id)
        except ValueError:
            result = await db.execute(
                select(Workspace).where(Workspace.slug == consumer_id, Workspace.parent_workspace_id.is_(None))
            )
            consumer = result.scalar_one_or_none()
            if not consumer:
                raise HTTPException(status_code=404, detail="Consumer not found")
            consumer_uuid = consumer.id

        # Verify consumer exists
        result = await db.execute(
            select(Workspace).where(Workspace.id == consumer_uuid, Workspace.parent_workspace_id.is_(None))
        )
        consumer = result.scalar_one_or_none()

        if not consumer:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Consumer not found"
            )

        # Get workspaces
        workspaces_result = await db.execute(
            select(Workspace).where(Workspace.parent_workspace_id == consumer.id).order_by(Workspace.created_at.desc())
        )
        workspaces = workspaces_result.scalars().all()

        return [
            WorkspaceSummary(
                id=w.id,
                name=w.name,
                slug=w.slug,
                status=w.status,
                db_type=w.db_type,
                created_at=w.created_at.isoformat()
            )
            for w in workspaces
        ]

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error listing workspaces for consumer {consumer_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list workspaces: {str(e)}"
        )
