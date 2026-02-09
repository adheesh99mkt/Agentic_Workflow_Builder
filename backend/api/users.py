"""
Users API Router
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel, EmailStr
from typing import Optional
import uuid

from database import get_db, set_tenant_context
from models import User, UserRole
from middleware.auth import get_current_user, require_any_role, TokenData
import logging

logger = logging.getLogger(__name__)

router = APIRouter()


class UserCreate(BaseModel):
    email: EmailStr
    keycloak_id: Optional[uuid.UUID] = None
    role: UserRole


class UserResponse(BaseModel):
    id: uuid.UUID
    tenant_id: uuid.UUID
    email: str
    role: UserRole
    custom_role_id: Optional[uuid.UUID] = None
    custom_role_name: Optional[str] = None
    is_active: bool
    email_verified: bool = False
    created_at: str
    
    class Config:
        from_attributes = True


@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(
    user_data: UserCreate,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(require_any_role(["platform_admin", "tenant_admin"]))
):
    """Create user in tenant"""
    
    if not current_user.tenant_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Tenant context required for user creation"
        )
    
    await set_tenant_context(db, current_user.tenant_id)
    
    # Handle Keycloak ID:
    # 1. If provided, use it.
    # 2. If not, try to create/fetch from Keycloak.
    # 3. If Keycloak fails (e.g. invalid config), fallback to placeholder (should be fixed in prod).
    final_keycloak_id = user_data.keycloak_id

    if not final_keycloak_id:
        try:
            # Need to import locally to avoid circular imports if any
            from services.keycloak_client import keycloak_client
            # This will create the user in Keycloak if they don't exist
            # And return their UUID
            kc_id_str = keycloak_client.create_user(user_data.email)
            final_keycloak_id = uuid.UUID(kc_id_str)
        except Exception as e:
            logger.warn(f"Failed to auto-create user in Keycloak: {e}. Using placeholder ID.")
            final_keycloak_id = uuid.uuid4()
    
    # Check if user already exists
    result = await db.execute(
        select(User).where(User.keycloak_id == final_keycloak_id)
    )
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User already exists"
        )
    
    tenant_uuid = uuid.UUID(current_user.tenant_id) if isinstance(current_user.tenant_id, str) else current_user.tenant_id
    new_user = User(
        tenant_id=tenant_uuid,
        keycloak_id=final_keycloak_id,
        email=user_data.email,
        role=user_data.role,
        is_active=True
    )
    
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)
    
    logger.info(f"Created user: {new_user.email}")
    
    return UserResponse(
        id=new_user.id,
        tenant_id=new_user.tenant_id,
        email=new_user.email,
        role=new_user.role,
        is_active=new_user.is_active,
        email_verified=False, # New users are not verified by default
        created_at=new_user.created_at.isoformat()
    )


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """
    Get current user information.
    Does NOT require X-Tenant-ID header, as this is how we discover it.
    """
    
    user_keycloak_id = uuid.UUID(current_user.user_id) if isinstance(current_user.user_id, str) else current_user.user_id
    
    logger.info(f"Fetching /me for Keycloak user_id: {user_keycloak_id}")
    
    # Query user directly by Keycloak ID (User table is unique by keycloak_id)
    # Join with Role to get custom role name
    from sqlalchemy.orm import joinedload
    result = await db.execute(
        select(User)
        .options(joinedload(User.custom_role))
        .where(User.keycloak_id == user_keycloak_id)
    )
    user = result.scalar_one_or_none()
    
    if not user:
        logger.warn(f"User with Keycloak ID {user_keycloak_id} not found in database.")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found in any workspace"
        )
    
    return UserResponse(
        id=user.id,
        tenant_id=user.tenant_id,
        email=user.email,
        role=user.role,
        custom_role_id=user.custom_role_id,
        custom_role_name=user.custom_role.name if user.custom_role else None,
        is_active=user.is_active,
        email_verified=False,
        created_at=user.created_at.isoformat()
    )


@router.get("/", response_model=list[UserResponse])
async def list_users(
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(require_any_role(["platform_admin", "tenant_admin"]))
):
    """List all users in tenant"""
    
    # Platform admins without tenant_id cannot list users
    if not current_user.tenant_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Tenant context required"
        )
    
    await set_tenant_context(db, current_user.tenant_id)
    
    tenant_id = uuid.UUID(current_user.tenant_id) if isinstance(current_user.tenant_id, str) else current_user.tenant_id
    # Query user directly by Keycloak ID (User table is unique by keycloak_id)
    # Join with Role to get custom role name
    from sqlalchemy.orm import joinedload
    result = await db.execute(
        select(User)
        .options(joinedload(User.custom_role))
        .where(User.tenant_id == tenant_id)
    )
    users = result.scalars().all()
    
    # Merge with Keycloak Status
    from services.keycloak_client import keycloak_client
    
    response = []
    for u in users:
        ev = False
        try:
            # Check if Keycloak ID is valid before fetching
            kc_user = keycloak_client.admin.get_user(str(u.keycloak_id))
            ev = kc_user.get('emailVerified', False)
        except:
            pass
            
        response.append(
            UserResponse(
                id=u.id,
                tenant_id=u.tenant_id,
                email=u.email,
                role=u.role,
                custom_role_id=u.custom_role_id,
                custom_role_name=u.custom_role.name if u.custom_role else None,
                is_active=u.is_active,
                email_verified=ev,
                created_at=u.created_at.isoformat()
            )
        )
    
    return response


class ResendVerificationRequest(BaseModel):
    email: EmailStr


@router.post("/resend-verification")
async def resend_verification_email(
    request: ResendVerificationRequest,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """
    Resend verification email to user
    Users can resend to themselves, admins can resend to any user in their tenant
    """
    from services.email_service import email_service
    
    # Check if user is requesting for themselves or is an admin
    is_admin = any(role in current_user.roles for role in ["platform_admin", "tenant_admin"])
    
    if not is_admin and current_user.email != request.email:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only resend verification email to yourself"
        )
    
    # Send verification email
    email_sent = await email_service.resend_verification_email(request.email)
    
    if not email_sent:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to send verification email. Please check SMTP configuration."
        )
    
    return {"message": f"Verification email sent to {request.email}"}


class InviteUserRequest(BaseModel):
    email: EmailStr
    role: UserRole = UserRole.tenant_user
    custom_role_id: Optional[uuid.UUID] = None


@router.post("/invite")
async def invite_user(
    request: InviteUserRequest,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(require_any_role(["platform_admin", "tenant_admin"]))
):
    """
    Invite a new user to the tenant
    Creates user in Keycloak and local DB, then sends invitation email
    """
    from services.email_service import email_service
    from services.keycloak_client import keycloak_client
    
    if not current_user.tenant_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Tenant context required"
        )
    
    # Check if user already exists in DB
    result = await db.execute(
        select(User).where(User.email == request.email)
    )
    existing_user = result.scalar_one_or_none()
    
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User already exists in this workspace"
        )
    
    try:
        # Create user in Keycloak (without password - they'll set it via email)
        kc_user_id_str = keycloak_client.create_user(
            email=request.email,
            first_name="",
            last_name="",
            password=None  # No password - user will set via email link
        )
        kc_user_uuid = uuid.UUID(kc_user_id_str)
        
    except Exception as e:
        logger.error(f"Failed to create user in Keycloak: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create user account: {str(e)}"
        )
    
    # Create user in local DB
    tenant_uuid = uuid.UUID(current_user.tenant_id)
    new_user = User(
        tenant_id=tenant_uuid,
        keycloak_id=kc_user_uuid,
        email=request.email,
        role=request.role,
        custom_role_id=request.custom_role_id,
        is_active=True
    )
    
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)
    
    logger.info(f"User {request.email} invited by {current_user.email}")
    
    # Send invitation email (non-blocking)
    try:
        email_sent = await email_service.send_invitation_email(
            user_email=request.email,
            invited_by=current_user.email
        )
        
        if not email_sent:
            logger.warning(f"Failed to send invitation email to {request.email}")
            # Don't fail the invitation if email fails
            
    except Exception as email_err:
        logger.error(f"Email service error: {email_err}")
        # Don't fail the invitation if email fails
    
    return {
        "message": f"User invited successfully. Invitation email sent to {request.email}",
        "user": UserResponse(
            id=new_user.id,
            tenant_id=new_user.tenant_id,
            email=new_user.email,
            role=new_user.role,
            is_active=new_user.is_active,
            email_verified=False,
            created_at=new_user.created_at.isoformat()
        )
    }


class ResetPasswordRequest(BaseModel):
    email: EmailStr


@router.post("/reset-password")
async def request_password_reset(request: ResetPasswordRequest):
    """
    Send password reset email to user
    Public endpoint - anyone can request password reset
    """
    from services.email_service import email_service
    
    # Always return success to prevent email enumeration
    # But only send email if user exists
    try:
        await email_service.send_password_reset_email(request.email)
    except Exception as e:
        logger.error(f"Failed to send password reset email: {e}")
    
    # Always return success message
    return {
        "message": "If an account exists with this email, a password reset link has been sent."
    }


class UserUpdate(BaseModel):
    role: Optional[UserRole] = None
    custom_role_id: Optional[uuid.UUID] = None


@router.patch("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: uuid.UUID,
    request: UserUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(require_any_role(["platform_admin", "tenant_admin"]))
):
    """Update user properties (e.g. role)"""
    if not current_user.tenant_id:
        raise HTTPException(status_code=400, detail="Tenant context required")
    
    await set_tenant_context(db, current_user.tenant_id)
    
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    if request.role is not None:
        user.role = request.role
    if request.custom_role_id is not None:
        user.custom_role_id = request.custom_role_id
    elif "custom_role_id" in request.model_fields_set and request.custom_role_id is None:
        user.custom_role_id = None
        
    await db.commit()
    await db.refresh(user)
    
    return UserResponse(
        id=user.id,
        tenant_id=user.tenant_id,
        email=user.email,
        role=user.role,
        is_active=user.is_active,
        email_verified=False, # We don't fetch KC status on update for speed
        created_at=user.created_at.isoformat()
    )


@router.post("/{user_id}/resend-invitation")
async def resend_user_invitation(
    user_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(require_any_role(["platform_admin", "tenant_admin"]))
):
    """Force resend invitation to an existing user"""
    from services.email_service import email_service
    
    if not current_user.tenant_id:
        raise HTTPException(status_code=400, detail="Tenant context required")
    
    await set_tenant_context(db, current_user.tenant_id)
    
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    success = await email_service.send_invitation_email(
        user_email=user.email,
        invited_by=current_user.email
    )
    
    if not success:
        raise HTTPException(status_code=500, detail="Failed to send email via Keycloak")
    
    return {"message": f"Invitation resent to {user.email}"}

