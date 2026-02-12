"""
Onboarding API Router
Handles initial tenant and user creation
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel
import uuid

from database import get_db
from models import Tenant, User, TenantStatus, DBType, UserRole, MasterRole, WorkspaceRole, RolePermissionMenuMapping, MasterPermissionMenu
from services.encryption import encrypt_credentials

import logging

logger = logging.getLogger(__name__)

router = APIRouter()

class OnboardingRequest(BaseModel):
    tenant_name: str
    tenant_slug: str
    user_email: str
    user_keycloak_id: uuid.UUID

class OnboardingResponse(BaseModel):
    tenant_id: uuid.UUID
    user_id: uuid.UUID
    message: str

# REMOVED: seed_default_roles function
# System workspace_roles are created automatically for each tenant.
# Custom roles should be created via POST /api/v1/roles/custom endpoint.

async def copy_master_role_permissions(db: AsyncSession, master_role_id: uuid.UUID, workspace_role_id: uuid.UUID):
    """
    Copy permission mappings from a master_role to a workspace_role.
    This ensures new workspace_roles get default permissions based on their master_role.

    Args:
        db: Database session
        master_role_id: Source master_role UUID
        workspace_role_id: Target workspace_role UUID
    """
    # Find all workspace_roles (of any tenant) that reference this master_role
    # and already have permission mappings (use as template)
    stmt = (
        select(RolePermissionMenuMapping.permission_id.distinct())
        .join(WorkspaceRole, WorkspaceRole.id == RolePermissionMenuMapping.workspace_role_id)
        .where(WorkspaceRole.master_role_id == master_role_id)
    )
    result = await db.execute(stmt)
    permission_ids = [row[0] for row in result.fetchall()]

    # If no existing mappings found (new system setup), skip (rely on seed script)
    if not permission_ids:
        logger.warning(f"No permission mappings found for master_role {master_role_id}. Run seed_menu_permissions.py to populate.")
        return

    # Copy permissions to new workspace_role
    for permission_id in permission_ids:
        mapping = RolePermissionMenuMapping(
            workspace_role_id=workspace_role_id,
            permission_id=permission_id
        )
        db.add(mapping)

    logger.info(f"Copied {len(permission_ids)} permissions to workspace_role {workspace_role_id}")

@router.post("/", response_model=OnboardingResponse, status_code=status.HTTP_201_CREATED)
async def onboard_tenant(
    request: OnboardingRequest,
    db: AsyncSession = Depends(get_db)
):
    # 1. Check if tenant slug already exists
    stmt = select(Tenant).where(Tenant.slug == request.tenant_slug)
    result = await db.execute(stmt)
    if result.scalars().first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Workspace name (slug) already taken"
        )

    # 2. Check if user already has a workspace
    user_stmt = select(User).where(User.keycloak_id == request.user_keycloak_id)
    user_result = await db.execute(user_stmt)
    if user_result.scalars().first():
         raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User is already associated with a workspace"
        )

    # 3. Create Tenant
    new_tenant = Tenant(
        name=request.tenant_name,
        slug=request.tenant_slug,
        status=TenantStatus.active,
        db_type=DBType.postgresql,
        db_config={"encrypted": encrypt_credentials({})},
        schema_metadata={"tables": {}},
        schema_version=0
    )
    db.add(new_tenant)
    await db.flush()

    logger.info(f"Created tenant: {new_tenant.slug} ({new_tenant.id})")

    # 4. Create system workspace_roles for this tenant (one for each master_role)
    stmt = select(MasterRole)
    result = await db.execute(stmt)
    all_master_roles = result.scalars().all()

    tenant_admin_workspace_role = None
    for master_role in all_master_roles:
        workspace_role = WorkspaceRole(
            tenant_id=new_tenant.id,
            master_role_id=master_role.id,
            is_system_role=True
        )
        db.add(workspace_role)
        await db.flush()

        # Copy permission mappings from master_role to this workspace_role
        await copy_master_role_permissions(db, master_role.id, workspace_role.id)

        # Keep reference to tenant_admin role
        if master_role.name == "tenant_admin":
            tenant_admin_workspace_role = workspace_role

    if not tenant_admin_workspace_role:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="System error: tenant_admin master role not found"
        )

    # 5. Create Admin User with workspace_role assignment
    new_user = User(
        tenant_id=new_tenant.id,
        keycloak_id=request.user_keycloak_id,
        email=request.user_email,
        workspace_role_id=tenant_admin_workspace_role.id,
        role_id=tenant_admin_workspace_role.master_role_id,
        role=UserRole.tenant_admin,
        is_active=True
    )
    db.add(new_user)

    await db.commit()
    await db.refresh(new_tenant)
    await db.refresh(new_user)
    
    return OnboardingResponse(
        tenant_id=new_tenant.id,
        user_id=new_user.id,
        message="Onboarding successful"
    )

class SignupRequest(BaseModel):
    first_name: str
    last_name: str
    email: str
    password: str
    workspace_name: str # e.g. "John's Workspace"
    workspace_slug: str # e.g. "johns-workspace"

class SignupResponse(BaseModel):
    user_id: uuid.UUID
    tenant_id: uuid.UUID
    message: str

@router.post("/signup", response_model=SignupResponse, status_code=status.HTTP_201_CREATED)
async def signup_user(
    request: SignupRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Full SaaS Signup Flow:
    1. Create User in Keycloak (with password)
    2. Create Tenant (Workspace)
    3. Create Local Admin User
    """
    
    # 1. Validation - Check if tenant slug exists locally first
    stmt = select(Tenant).where(Tenant.slug == request.workspace_slug)
    result = await db.execute(stmt)
    if result.scalars().first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Workspace URL '{request.workspace_slug}' is already taken."
        )

    # 1b. Check if email already exists in our database
    user_stmt = select(User).where(User.email == request.email)
    user_result = await db.execute(user_stmt)
    if user_result.scalars().first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This email address is already registered. Please login instead."
        )

    # 2. Create User in Keycloak
    try:
        from services.keycloak_client import keycloak_client
        # Check if user exists in Keycloak before attempting creation
        existing_users = keycloak_client.admin.get_users({"email": request.email})
        if existing_users:
             raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="This email address is already registered in our identity system."
            )

        kc_user_id_str = keycloak_client.create_user(
            email=request.email,
            first_name=request.first_name,
            last_name=request.last_name,
            password=request.password
        )
        kc_user_uuid = uuid.UUID(kc_user_id_str)

        # Assign consumer_admin client role in Keycloak
        role_assigned = keycloak_client.assign_client_role(kc_user_id_str, "consumer_admin")
        if not role_assigned:
            logger.warning(f"Failed to assign consumer_admin role to {request.email} in Keycloak")
            # Don't fail signup - the database role is more important
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Signup Keycloak Error: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to create account: {str(e)}"
        )

    # 3. Create Tenant & User in Postgres ( Transaction )
    try:
        # Create Tenant
        new_tenant = Tenant(
            name=request.workspace_name,
            slug=request.workspace_slug,
            status=TenantStatus.active,
            db_type=DBType.postgresql,
            db_config={"encrypted": encrypt_credentials({})},
            schema_metadata={"tables": {}},
            schema_version=0
        )
        db.add(new_tenant)
        await db.flush() # Get ID

        # 3b. Create workspace_roles for this tenant (one instance per master_role)
        stmt = select(MasterRole)
        result = await db.execute(stmt)
        all_master_roles = result.scalars().all()

        consumer_admin_workspace_role = None
        for master_role in all_master_roles:
            workspace_role = WorkspaceRole(
                tenant_id=new_tenant.id,
                master_role_id=master_role.id,
                is_system_role=True
            )
            db.add(workspace_role)
            await db.flush()  # Get workspace_role.id

            # Copy permission mappings from master_role to this workspace_role
            await copy_master_role_permissions(db, master_role.id, workspace_role.id)

            # Keep reference to consumer_admin role
            if master_role.name == "consumer_admin":
                consumer_admin_workspace_role = workspace_role

        if not consumer_admin_workspace_role:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="System error: consumer_admin master role not found"
            )

        # Create Local User linked to Tenant with workspace_role_id
        new_user = User(
            tenant_id=new_tenant.id,
            keycloak_id=kc_user_uuid,
            email=request.email,
            workspace_role_id=consumer_admin_workspace_role.id,  # PRIMARY (new system)
            role_id=consumer_admin_workspace_role.master_role_id,  # LEGACY reference
            role=UserRole.consumer_admin,  # LEGACY enum (signup is consumer_admin only)
            is_active=True
        )
        db.add(new_user)

        await db.commit()
        
        logger.info(f"Signup complete for {request.email} in {new_tenant.slug}")
        
        # 4. Send verification email (non-blocking - don't fail signup if email fails)
        try:
            from services.email_service import email_service
            email_sent = await email_service.send_verification_email(request.email)
            if email_sent:
                logger.info(f"Verification email sent to {request.email}")
            else:
                logger.warning(f"Failed to send verification email to {request.email}")
        except Exception as email_err:
            logger.error(f"Email service error: {email_err}")
            # Don't fail the signup if email fails
        
        return SignupResponse(
            user_id=new_user.id,
            tenant_id=new_tenant.id,
            message="Account created successfully. Please check your email to verify your account."
        )

    except Exception as db_err:
        await db.rollback()
        # Cleanup: Try to delete the orphaned Keycloak user so they can try again
        # keycloak_client.delete_user(kc_user_uuid) # TODO: Implement delete in KeycloakManager
        logger.error(f"Signup DB Error: {db_err}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to initialize workspace. Please contact support."
        )
