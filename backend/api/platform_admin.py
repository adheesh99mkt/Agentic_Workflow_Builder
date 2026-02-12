"""
Platform Admin API
Platform-level administrative functions for tenant provisioning and management.

**RESTRICTED ACCESS**: Platform administrators only

Features:
- Automated tenant provisioning
- User creation and tenant assignment
- Tenant activation/deactivation
- Platform-wide statistics
"""

import logging
import uuid
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from middleware.auth import get_current_user, TokenData
from models import Tenant, User, MasterRole, WorkspaceRole
# from services.keycloak_client import keycloak_client  # Not needed for now
# from services.email_service import EmailService  # Not needed for now

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/platform", tags=["Platform Admin"])


# ==================== Request/Response Models ====================

class TenantProvisionRequest(BaseModel):
    company_name: str = Field(..., min_length=2, max_length=100)
    admin_email: EmailStr = Field(..., description="Email for tenant admin user")
    admin_name: str = Field(..., min_length=2, max_length=100)
    parent_tenant_id: Optional[str] = Field(
        default=None,
        description="Parent tenant ID for B2B2B hierarchy"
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
                "parent_tenant_id": None,
                "plan_type": "trial"
            }
        }


class TenantProvisionResponse(BaseModel):
    tenant_id: str
    tenant_slug: str
    admin_user_id: str
    admin_email: str
    keycloak_group_created: bool
    welcome_email_sent: bool
    provisioning_status: str


class TenantUpdateRequest(BaseModel):
    status: Optional[str] = None
    plan_type: Optional[str] = None


class PlatformStatsResponse(BaseModel):
    total_tenants: int
    active_tenants: int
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

@router.post("/tenants", response_model=TenantProvisionResponse)
async def provision_tenant(
    provision_request: TenantProvisionRequest,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """
    **Platform Admin Only**: Provision a new tenant with automated setup.

    Workflow:
    1. Create tenant in database
    2. Create Keycloak realm group
    3. Create admin user in Keycloak
    4. Assign admin to tenant group
    5. Send welcome email with setup instructions
    """
    verify_platform_admin(current_user)

    try:
        # 1. Create tenant in database
        tenant_slug = provision_request.company_name.lower().replace(" ", "-")

        # Check if tenant slug already exists
        existing = await db.execute(
            select(Tenant).where(Tenant.slug == tenant_slug)
        )
        if existing.scalar_one_or_none():
            # Add unique suffix
            tenant_slug = f"{tenant_slug}-{uuid.uuid4().hex[:6]}"

        tenant = Tenant(
            id=uuid.uuid4(),
            name=provision_request.company_name,
            slug=tenant_slug,
            status="active",
            plan_type=provision_request.plan_type,
            parent_tenant_id=(
                uuid.UUID(provision_request.parent_tenant_id)
                if provision_request.parent_tenant_id
                else None
            )
        )

        db.add(tenant)
        await db.flush()

        logger.info(f"Created tenant: {tenant.id} ({tenant.name})")

        # 2. Create Keycloak realm group for tenant
        keycloak_group_created = False
        # TODO: Integrate with Keycloak for group creation
        # try:
        #     kc_admin = keycloak_client
        #     group_name = f"tenant_{tenant.slug}"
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
            tenant_id=tenant.id,
            status="active"
        )

        db.add(admin_user)
        await db.flush()

        logger.info(f"Created admin user: {admin_user.id} ({admin_user.email})")

        # 4. Assign admin role to user using workspace_roles
        # Get tenant_admin master_role
        master_role_result = await db.execute(
            select(MasterRole).where(MasterRole.name == "tenant_admin")
        )
        master_role = master_role_result.scalar_one_or_none()

        if not master_role:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Master role 'tenant_admin' not found"
            )

        # Get system workspace_role for tenant_admin in this tenant
        workspace_role_result = await db.execute(
            select(WorkspaceRole).where(
                WorkspaceRole.tenant_id == tenant.id,
                WorkspaceRole.master_role_id == master_role.id,
                WorkspaceRole.is_system_role == True
            )
        )
        workspace_role = workspace_role_result.scalar_one_or_none()

        if not workspace_role:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="System workspace_role for tenant_admin not found. Run seed script first."
            )

        # Assign workspace_role to admin user
        admin_user.workspace_role_id = workspace_role.id
        admin_user.role_id = master_role.id  # For backwards compatibility

        await db.commit()

        logger.info(
            f"Created tenant membership for user {admin_user.id} "
            f"with role {admin_role.name}"
        )

        # 5. Send welcome email
        welcome_email_sent = False
        # TODO: Integrate with email service
        # try:
        #     email_service = EmailService()
        #     await email_service.send_welcome_email(
        #         to_email=admin_user.email,
        #         tenant_name=tenant.name,
        #         login_url=f"{settings.frontend_url}/login"
        #     )
        #     welcome_email_sent = True
        #     logger.info(f"Sent welcome email to {admin_user.email}")
        # except Exception as e:
        #     logger.warning(f"Failed to send welcome email: {e}")

        return TenantProvisionResponse(
            tenant_id=str(tenant.id),
            tenant_slug=tenant.slug,
            admin_user_id=str(admin_user.id),
            admin_email=admin_user.email,
            keycloak_group_created=keycloak_group_created,
            welcome_email_sent=welcome_email_sent,
            provisioning_status="success"
        )

    except Exception as e:
        await db.rollback()
        logger.error(f"Tenant provisioning failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Tenant provisioning failed: {str(e)}"
        )


@router.get("/tenants")
async def list_all_tenants(
    status_filter: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """
    **Platform Admin Only**: List all tenants across the platform.
    """
    verify_platform_admin(current_user)

    query = select(Tenant)

    if status_filter:
        query = query.where(Tenant.status == status_filter)

    query = query.offset(skip).limit(limit)

    result = await db.execute(query)
    tenants = result.scalars().all()

    return {
        "tenants": [
            {
                "id": str(tenant.id),
                "name": tenant.name,
                "slug": tenant.slug,
                "status": tenant.status,
                "plan_type": tenant.plan_type,
                "parent_tenant_id": str(tenant.parent_tenant_id) if tenant.parent_tenant_id else None,
                "created_at": tenant.created_at.isoformat()
            }
            for tenant in tenants
        ],
        "count": len(tenants)
    }


@router.put("/tenants/{tenant_id}")
async def update_tenant_settings(
    tenant_id: str,
    update_request: TenantUpdateRequest,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """
    **Platform Admin Only**: Update tenant settings.
    """
    verify_platform_admin(current_user)

    result = await db.execute(
        select(Tenant).where(Tenant.id == uuid.UUID(tenant_id))
    )
    tenant = result.scalar_one_or_none()

    if not tenant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tenant not found"
        )

    # Update fields
    if update_request.status:
        tenant.status = update_request.status

    if update_request.plan_type:
        tenant.plan_type = update_request.plan_type

    await db.commit()

    logger.info(f"Updated tenant {tenant_id} settings")

    return {
        "tenant_id": str(tenant.id),
        "name": tenant.name,
        "status": tenant.status,
        "plan_type": tenant.plan_type
    }


@router.delete("/tenants/{tenant_id}")
async def deactivate_tenant(
    tenant_id: str,
    permanent: bool = False,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """
    **Platform Admin Only**: Deactivate (soft delete) or permanently delete a tenant.
    """
    verify_platform_admin(current_user)

    result = await db.execute(
        select(Tenant).where(Tenant.id == uuid.UUID(tenant_id))
    )
    tenant = result.scalar_one_or_none()

    if not tenant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tenant not found"
        )

    if permanent:
        # Permanent deletion (use with extreme caution)
        await db.delete(tenant)
        action = "deleted"
    else:
        # Soft delete
        tenant.status = "inactive"
        action = "deactivated"

    await db.commit()

    logger.warning(f"Tenant {tenant_id} {action} by admin {current_user.id}")

    return {
        "tenant_id": str(tenant.id),
        "action": action,
        "status": "success"
    }


@router.post("/tenants/{tenant_id}/users")
async def invite_user_to_tenant(
    tenant_id: str,
    user_email: EmailStr,
    user_name: str,
    role_name: str = "member",
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """
    **Platform Admin Only**: Invite a user to a specific tenant.
    """
    verify_platform_admin(current_user)

    # Verify tenant exists
    tenant_result = await db.execute(
        select(Tenant).where(Tenant.id == uuid.UUID(tenant_id))
    )
    tenant = tenant_result.scalar_one_or_none()

    if not tenant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tenant not found"
        )

    # Get master_role by name (use role_name or default to tenant_user)
    master_role_result = await db.execute(
        select(MasterRole).where(MasterRole.name == role_name)
    )
    master_role = master_role_result.scalar_one_or_none()

    if not master_role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Master role '{role_name}' not found"
        )

    # Get system workspace_role for this tenant + master_role
    workspace_role_result = await db.execute(
        select(WorkspaceRole).where(
            WorkspaceRole.tenant_id == tenant.id,
            WorkspaceRole.master_role_id == master_role.id,
            WorkspaceRole.is_system_role == True
        )
    )
    workspace_role = workspace_role_result.scalar_one_or_none()

    if not workspace_role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"System workspace_role for '{role_name}' not found in tenant"
        )

    # Create user with workspace_role assignment
    user = User(
        id=uuid.uuid4(),
        keycloak_id=str(uuid.uuid4()),  # Placeholder
        email=user_email,
        name=user_name,
        tenant_id=tenant.id,
        workspace_role_id=workspace_role.id,
        role_id=master_role.id,  # For backwards compatibility
        status="pending"
    )

    db.add(user)

    await db.commit()

    logger.info(f"Invited user {user_email} to tenant {tenant_id}")

    return {
        "user_id": str(user.id),
        "email": user.email,
        "tenant_id": str(tenant.id),
        "role": role_name,
        "status": "invited"
    }


@router.get("/stats", response_model=PlatformStatsResponse)
async def get_platform_stats(
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """
    **Platform Admin Only**: Get platform-wide statistics.
    """
    verify_platform_admin(current_user)

    # Count tenants
    total_tenants_result = await db.execute(select(func.count(Tenant.id)))
    total_tenants = total_tenants_result.scalar() or 0

    active_tenants_result = await db.execute(
        select(func.count(Tenant.id)).where(Tenant.status == "active")
    )
    active_tenants = active_tenants_result.scalar() or 0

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
        total_tenants=total_tenants,
        active_tenants=active_tenants,
        total_users=total_users,
        total_agents=total_agents,
        total_executions=total_executions
    )
