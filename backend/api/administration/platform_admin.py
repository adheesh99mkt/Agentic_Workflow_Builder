"""
Platform Admin API
Platform-level administrative functions for workspace provisioning and management.

**RESTRICTED ACCESS**: Platform administrators only

Features:
- Automated workspace provisioning
- User creation and workspace assignment
- Workspace activation/deactivation
- Platform-wide statistics
"""

import logging
import uuid
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from backend.database import get_db
from backend.middleware.auth import get_current_user, TokenData
from backend.models import Workspace, User, MasterRole, WorkspaceRole
# from backend.services.keycloak_client import keycloak_client  # Not needed for now
# from backend.services.email_service import EmailService  # Not needed for now

logger = logging.getLogger(__name__)

platform_admin_router = APIRouter(prefix="/platform_admin", tags=["platform_admin"])


# ==================== Request/Response Models ====================

class WorkspaceProvisionRequest(BaseModel):
    company_name: str = Field(..., min_length=2, max_length=100)
    admin_email: EmailStr = Field(..., description="Email for workspace admin user")
    admin_name: str = Field(..., min_length=2, max_length=100)
    parent_workspace_id: Optional[str] = Field(
        default=None,
        description="Parent workspace ID for B2B2B hierarchy"
    )
    plan_type: str = Field(
        default="trial",
        description="Subscription plan type"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "company_name": "Acme Corporation",
                "admin_email": "admin@acme.com",
                "admin_name": "John Doe",
                "parent_workspace_id": None,
                "plan_type": "trial"
            }
        }


class WorkspaceProvisionResponse(BaseModel):
    workspace_id: str
    workspace_slug: str
    admin_user_id: str
    admin_email: str
    keycloak_group_created: bool
    welcome_email_sent: bool
    provisioning_status: str


class WorkspaceUpdateRequest(BaseModel):
    status: Optional[str] = None
    plan_type: Optional[str] = None


class PlatformStatsResponse(BaseModel):
    total_workspaces: int
    active_workspaces: int
    total_users: int
    total_agents: int
    total_executions: int


# ==================== Helper Functions ====================

def verify_platform_admin(current_user: TokenData):
    """
    Verify that the current user is a platform administrator.
    """
    # Check if user has platform_admin role
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Platform admin access required"
        )

    # Check for platform_admin role from token
    if "platform_admin" not in current_user.roles:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Platform admin access required"
        )

    logger.debug(f"Platform admin check passed for user {current_user.user_id}")
    return current_user


# ==================== API Endpoints ====================

@platform_admin_router.post("/workspaces", response_model=WorkspaceProvisionResponse)
async def provision_workspace(
    provision_request: WorkspaceProvisionRequest,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """
    **Platform Admin Only**: Provision a new workspace with automated setup.

    Workflow:
    1. Create workspace in database
    2. Create Keycloak realm group
    3. Create admin user in Keycloak
    4. Assign admin to workspace group
    5. Send welcome email with setup instructions
    """
    verify_platform_admin(current_user)

    try:
        # 1. Create workspace in database
        workspace_slug = provision_request.company_name.lower().replace(" ", "-")

        # Check if workspace slug already exists
        existing = await db.execute(
            select(Workspace).where(Workspace.slug == workspace_slug)
        )
        if existing.scalar_one_or_none():
            # Add unique suffix
            workspace_slug = f"{workspace_slug}-{uuid.uuid4().hex[:6]}"

        workspace = Workspace(
            id=uuid.uuid4(),
            name=provision_request.company_name,
            slug=workspace_slug,
            status="active",
            plan_type=provision_request.plan_type,
            parent_workspace_id=(
                uuid.UUID(provision_request.parent_workspace_id)
                if provision_request.parent_workspace_id
                else None
            )
        )

        db.add(workspace)
        await db.flush()

        logger.info(f"Created workspace: {workspace.id} ({workspace.name})")

        # 2. Create Keycloak realm group for workspace
        keycloak_group_created = False
        # TODO: Integrate with Keycloak for group creation
        # try:
        #     kc_admin = keycloak_client
        #     group_name = f"workspace_{workspace.slug}"
        #     # kc_admin.create_group({"name": group_name})
        #     keycloak_group_created = True
        #     logger.info(f"Created Keycloak group: {group_name}")
        # except Exception as e:
        #     logger.warning(f"Failed to create Keycloak group: {e}")

        # 3. Create admin user in database and Keycloak
        keycloak_id = str(uuid.uuid4())  # Placeholder, should come from Keycloak

        admin_user = User(
            id=uuid.uuid4(),
            keycloak_id=keycloak_id,
            email=provision_request.admin_email,
            name=provision_request.admin_name,
            workspace_id=workspace.id,
            status="active"
        )

        db.add(admin_user)
        await db.flush()

        logger.info(f"Created admin user: {admin_user.id} ({admin_user.email})")

        # 4. Assign admin role to user using workspace_roles
        # Get workspace_admin master_role
        master_role_result = await db.execute(
            select(MasterRole).where(MasterRole.name == "workspace_admin")
        )
        master_role = master_role_result.scalar_one_or_none()

        if not master_role:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Master role 'workspace_admin' not found"
            )

        # Get system workspace_role for workspace_admin in this workspace
        workspace_role_result = await db.execute(
            select(WorkspaceRole).where(
                WorkspaceRole.workspace_id == workspace.id,
                WorkspaceRole.master_role_id == master_role.id,
                WorkspaceRole.is_system_role == True
            )
        )
        workspace_role = workspace_role_result.scalar_one_or_none()

        if not workspace_role:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="System workspace_role for workspace_admin not found. Run seed script first."
            )

        # Assign workspace_role to admin user
        admin_user.workspace_role_id = workspace_role.id
        admin_user.auth_role_id = master_role.id  # LEGACY reference

        await db.commit()

        logger.info(
            f"Created workspace membership for user {admin_user.id} "
            f"with role {admin_role.name}"
        )

        # 5. Send welcome email
        welcome_email_sent = False
        # TODO: Integrate with email service
        # try:
        #     email_service = EmailService()
        #     await email_service.send_welcome_email(
        #         to_email=admin_user.email,
        #         workspace_name=workspace.name,
        #         login_url=f"{settings.frontend_url}/login"
        #     )
        #     welcome_email_sent = True
        #     logger.info(f"Sent welcome email to {admin_user.email}")
        # except Exception as e:
        #     logger.warning(f"Failed to send welcome email: {e}")

        return WorkspaceProvisionResponse(
            workspace_id=str(workspace.id),
            workspace_slug=workspace.slug,
            admin_user_id=str(admin_user.id),
            admin_email=admin_user.email,
            keycloak_group_created=keycloak_group_created,
            welcome_email_sent=welcome_email_sent,
            provisioning_status="success"
        )

    except Exception as e:
        await db.rollback()
        logger.error(f"Workspace provisioning failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Workspace provisioning failed: {str(e)}"
        )


@platform_admin_router.get("/workspaces")
async def list_all_workspaces(
    status_filter: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """
    **Platform Admin Only**: List all workspaces across the platform.
    """
    verify_platform_admin(current_user)

    query = select(Workspace)

    if status_filter:
        query = query.where(Workspace.status == status_filter)

    query = query.offset(skip).limit(limit)

    result = await db.execute(query)
    workspaces = result.scalars().all()

    return {
        "workspaces": [
            {
                "id": str(workspace.id),
                "name": workspace.name,
                "slug": workspace.slug,
                "status": workspace.status,
                "plan_type": workspace.plan_type,
                "parent_workspace_id": str(workspace.parent_workspace_id) if workspace.parent_workspace_id else None,
                "created_at": workspace.created_at.isoformat()
            }
            for workspace in workspaces
        ],
        "count": len(workspaces)
    }


@platform_admin_router.put("/workspaces/{workspace_id}")
async def update_workspace_settings(
    workspace_id: str,
    update_request: WorkspaceUpdateRequest,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """
    **Platform Admin Only**: Update workspace settings.
    """
    verify_platform_admin(current_user)

    result = await db.execute(
        select(Workspace).where(Workspace.id == uuid.UUID(workspace_id))
    )
    workspace = result.scalar_one_or_none()

    if not workspace:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workspace not found"
        )

    # Update fields
    if update_request.status:
        workspace.status = update_request.status

    if update_request.plan_type:
        workspace.plan_type = update_request.plan_type

    await db.commit()

    logger.info(f"Updated workspace {workspace_id} settings")

    return {
        "workspace_id": str(workspace.id),
        "name": workspace.name,
        "status": workspace.status,
        "plan_type": workspace.plan_type
    }


@platform_admin_router.delete("/workspaces/{workspace_id}")
async def deactivate_workspace(
    workspace_id: str,
    permanent: bool = False,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """
    **Platform Admin Only**: Deactivate (soft delete) or permanently delete a workspace.
    """
    verify_platform_admin(current_user)

    result = await db.execute(
        select(Workspace).where(Workspace.id == uuid.UUID(workspace_id))
    )
    workspace = result.scalar_one_or_none()

    if not workspace:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workspace not found"
        )

    if permanent:
        # Permanent deletion (use with extreme caution)
        await db.delete(workspace)
        action = "deleted"
    else:
        # Soft delete
        workspace.status = "inactive"
        action = "deactivated"

    await db.commit()

    logger.warning(f"Workspace {workspace_id} {action} by admin {current_user.id}")

    return {
        "workspace_id": str(workspace.id),
        "action": action,
        "status": "success"
    }


@platform_admin_router.post("/workspaces/{workspace_id}/users")
async def invite_user_to_workspace(
    workspace_id: str,
    user_email: EmailStr,
    user_name: str,
    role_name: str = "member",
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """
    **Platform Admin Only**: Invite a user to a specific workspace.
    """
    verify_platform_admin(current_user)

    # Verify workspace exists
    workspace_result = await db.execute(
        select(Workspace).where(Workspace.id == uuid.UUID(workspace_id))
    )
    workspace = workspace_result.scalar_one_or_none()

    if not workspace:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workspace not found"
        )

    # Get master_role by name (use role_name or default to workspace_user)
    master_role_result = await db.execute(
        select(MasterRole).where(MasterRole.name == role_name)
    )
    master_role = master_role_result.scalar_one_or_none()

    if not master_role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Master role '{role_name}' not found"
        )

    # Get system workspace_role for this workspace + master_role
    workspace_role_result = await db.execute(
        select(WorkspaceRole).where(
            WorkspaceRole.workspace_id == workspace.id,
            WorkspaceRole.master_role_id == master_role.id,
            WorkspaceRole.is_system_role == True
        )
    )
    workspace_role = workspace_role_result.scalar_one_or_none()

    if not workspace_role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"System workspace_role for '{role_name}' not found in workspace"
        )

    # Create user with workspace_role assignment
    user = User(
        id=uuid.uuid4(),
        keycloak_id=str(uuid.uuid4()),  # Placeholder
        email=user_email,
        name=user_name,
        workspace_id=workspace.id,
        workspace_role_id=workspace_role.id,
        role_id=master_role.id,  # For backwards compatibility
        status="pending"
    )

    db.add(user)

    await db.commit()

    logger.info(f"Invited user {user_email} to workspace {workspace_id}")

    return {
        "user_id": str(user.id),
        "email": user.email,
        "workspace_id": str(workspace.id),
        "role": role_name,
        "status": "invited"
    }


@platform_admin_router.get("/stats", response_model=PlatformStatsResponse)
async def get_platform_stats(
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """
    **Platform Admin Only**: Get platform-wide statistics.
    """
    verify_platform_admin(current_user)

    # Count workspaces
    total_workspaces_result = await db.execute(select(func.count(Workspace.id)))
    total_workspaces = total_workspaces_result.scalar() or 0

    active_workspaces_result = await db.execute(
        select(func.count(Workspace.id)).where(Workspace.status == "active")
    )
    active_workspaces = active_workspaces_result.scalar() or 0

    # Count users
    total_users_result = await db.execute(select(func.count(User.id)))
    total_users = total_users_result.scalar() or 0

    # Count agents
    from models import Agent
    total_agents_result = await db.execute(select(func.count(Agent.id)))
    total_agents = total_agents_result.scalar() or 0

    # Count executions
    from models import AgentExecution
    total_executions_result = await db.execute(select(func.count(AgentExecution.id)))
    total_executions = total_executions_result.scalar() or 0

    return PlatformStatsResponse(
        total_workspaces=total_workspaces,
        active_workspaces=active_workspaces,
        total_users=total_users,
        total_agents=total_agents,
        total_executions=total_executions
    )
