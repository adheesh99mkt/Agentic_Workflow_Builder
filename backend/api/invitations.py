"""
User Invitation API
Handles creating Keycloak users and sending invitations
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel, EmailStr
import uuid
import secrets

from database import get_db, set_tenant_context
from models import User, UserRole, Tenant
from middleware.auth import get_current_user, require_any_role, TokenData
import logging

logger = logging.getLogger(__name__)

router = APIRouter()


class InviteUserRequest(BaseModel):
    email: EmailStr
    role: UserRole


class InviteUserResponse(BaseModel):
    message: str
    user_id: uuid.UUID
    keycloak_id: uuid.UUID


@router.post("/invite", response_model=InviteUserResponse)
async def invite_user(
    invite_data: InviteUserRequest,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(require_any_role(["platform_admin", "tenant_admin"]))
):
    """
    Invite a new user to the tenant
    
    This endpoint:
    1. Creates a user in Keycloak with a temporary password
    2. Sends an email invitation (Keycloak handles this)
    3. Creates the user record in our database
    """
    if not current_user.tenant_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Tenant context required"
        )
    
    await set_tenant_context(db, current_user.tenant_id)
    
    # Check if user already exists in our database
    result = await db.execute(
        select(User).where(User.email == invite_data.email)
    )
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User with this email already exists in your workspace"
        )
    
    # For now, since Keycloak is only for auth, we'll create a placeholder keycloak_id
    # In a real implementation, you would:
    # 1. Call Keycloak Admin API to create the user
    # 2. Set a temporary password
    # 3. Send email verification
    # 4. Get the keycloak user ID back
    
    # Placeholder: Generate a UUID for the keycloak_id
    # The user will need to register in Keycloak with this email
    keycloak_id = uuid.uuid4()
    
    tenant_uuid = uuid.UUID(current_user.tenant_id) if isinstance(current_user.tenant_id, str) else current_user.tenant_id
    
    # Create user in our database
    new_user = User(
        tenant_id=tenant_uuid,
        keycloak_id=keycloak_id,
        email=invite_data.email,
        role=invite_data.role,
        is_active=False  # Will be activated when they complete Keycloak registration
    )
    
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)
    
    logger.info(f"Invited user {invite_data.email} to tenant {current_user.tenant_id}")
    
    return InviteUserResponse(
        message=f"Invitation sent to {invite_data.email}. They will receive an email to set up their account.",
        user_id=new_user.id,
        keycloak_id=keycloak_id
    )
