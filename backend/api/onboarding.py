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
from models import Tenant, User, TenantStatus, DBType, UserRole, Role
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

async def seed_default_roles(db: AsyncSession, tenant_id: uuid.UUID):
    """Seed standard roles for a new tenant"""
    default_roles = [
        Role(
            tenant_id=tenant_id,
            name="Admin",
            description="Full administrative access to the workspace and team settings",
            permissions=["dashboard", "agents", "library", "executions", "schema", "database", "api-keys", "users", "roles"]
        ),
        Role(
            tenant_id=tenant_id,
            name="User",
            description="Standard access to create and run AI agents",
            permissions=["dashboard", "agents", "library", "executions"]
        ),
        Role(
            tenant_id=tenant_id,
            name="Data Specialist",
            description="Focus on dataset management and schema mappings",
            permissions=["dashboard", "schema", "database"]
        ),
        Role(
            tenant_id=tenant_id,
            name="Agent Operator",
            description="Manage and monitor active AI agents",
            permissions=["dashboard", "agents", "executions", "library"]
        ),
        Role(
            tenant_id=tenant_id,
            name="Auditor",
            description="Read-only access to system activity and logs",
            permissions=["dashboard", "executions", "api-keys"]
        )
    ]
    db.add_all(default_roles)
    return default_roles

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

    # 2. Create Admin User
    new_user = User(
        tenant_id=new_tenant.id,
        keycloak_id=request.user_keycloak_id,
        email=request.user_email,
        role=UserRole.tenant_admin,
        is_active=True
    )
    db.add(new_user)
    
    # 3. Seed Default Roles
    await seed_default_roles(db, new_tenant.id)
    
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
        
        # Create Local User linked to Tenant
        new_user = User(
            tenant_id=new_tenant.id,
            keycloak_id=kc_user_uuid,
            email=request.email,
            role=UserRole.tenant_admin, # Creator is Admin
            is_active=True
        )
        db.add(new_user)
        # 3b. Seed Default Custom Roles
        await seed_default_roles(db, new_tenant.id)
        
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
