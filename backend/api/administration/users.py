"""
Users API Router
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel, EmailStr
from typing import Optional
import uuid

from ...database import get_db, set_workspace_context
from ...models import User, UserRole, WorkspaceRole, MasterRole, Workspace
from ...middleware.auth import get_current_user, require_any_role, require_any_permission, TokenData, get_user_menu_items
import logging

logger = logging.getLogger(__name__)

users_router = APIRouter(prefix='/users', tags=['users'])


class UserCreate(BaseModel):
    email: EmailStr
    keycloak_id: Optional[uuid.UUID] = None
    role: UserRole


class WorkspaceRoleInfo(BaseModel):
    """Workspace role information for authorization"""
    id: uuid.UUID
    master_role_id: uuid.UUID
    master_role_name: str  # consumer_admin, workspace_admin, etc.
    is_system_role: bool
    custom_role_name: Optional[str] = None  # For custom roles
    custom_role_description: Optional[str] = None  # For custom roles

class MenuItem(BaseModel):
    """Menu item for dynamic navigation (per plan: permission-driven, display_name for UI)"""
    id: str
    name: str
    display_name: str  # User-friendly label
    url_pattern: str
    route: str  # Frontend path e.g. /workspaces, /agents
    icon: Optional[str] = None
    parent_id: Optional[str] = None
    display_order: int

def _resolve_user_role(user) -> Optional[UserRole]:
    """Resolve UserRole from auth_role or workspace_role.master_role.name."""
    if user.auth_role is not None:
        return user.auth_role
    if user.workspace_role and user.workspace_role.master_role:
        try:
            return UserRole(user.workspace_role.master_role.name)
        except ValueError:
            pass
    return None


class UserResponse(BaseModel):
    id: uuid.UUID
    workspace_id: uuid.UUID
    email: str
    role: Optional[UserRole] = None  # LEGACY enum (from auth_role or workspace_role)
    workspace_role: Optional[WorkspaceRoleInfo] = None  # PRIMARY (handles both system and custom roles)
    is_active: bool
    email_verified: bool = False
    created_at: str
    menu_items: list[MenuItem] = []  # Dynamic menu based on permissions

    class Config:
        from_attributes = True


# First implementation removed - keeping only the comprehensive version below


@users_router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(
    user_data: UserCreate,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(require_any_permission(["user.manage", "manage_users"]))
):
    """Create user in workspace"""
    
    if not current_user.workspace_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Workspace context required for user creation"
        )
    
    await set_workspace_context(db, current_user.workspace_id)
    
    # Handle Keycloak ID:
    # 1. If provided, use it.
    # 2. If not, try to create/fetch from Keycloak.
    # 3. If Keycloak fails (e.g. invalid config), fallback to placeholder (should be fixed in prod).
    final_keycloak_id = user_data.keycloak_id

    if not final_keycloak_id:
        try:
            # Need to import locally to avoid circular imports if any
            from backend.services.profile.keycloak_client import keycloak_client_service as keycloak_client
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
    
    workspace_uuid = uuid.UUID(current_user.workspace_id) if isinstance(current_user.workspace_id, str) else current_user.workspace_id
    # Resolve workspace_role_id from user_data.role (master_role for this workspace)
    mr_stmt = select(MasterRole).where(MasterRole.name == user_data.role.value)
    mr_result = await db.execute(mr_stmt)
    master_role = mr_result.scalar_one_or_none()
    if not master_role:
        raise HTTPException(status_code=400, detail=f"Master role {user_data.role.value} not found")
    wr_stmt = select(WorkspaceRole).where(
        WorkspaceRole.workspace_id == workspace_uuid,
        WorkspaceRole.master_role_id == master_role.id,
        WorkspaceRole.is_system_role == True,
    )
    wr_result = await db.execute(wr_stmt)
    workspace_role = wr_result.scalar_one_or_none()
    if not workspace_role:
        raise HTTPException(status_code=400, detail=f"Workspace role for {user_data.role.value} not found in this workspace")
    new_user = User(
        workspace_id=workspace_uuid,
        keycloak_id=final_keycloak_id,
        email=user_data.email,
        workspace_role_id=workspace_role.id,
        auth_role_id=master_role.id,
        auth_role=user_data.role,
        is_active=True
    )
    
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)
    
    logger.info(f"Created user: {new_user.email}")
    
    return UserResponse(
        id=new_user.id,
        workspace_id=new_user.workspace_id,
        email=new_user.email,
        role=_resolve_user_role(new_user),
        is_active=new_user.is_active,
        email_verified=False, # New users are not verified by default
        created_at=new_user.created_at.isoformat()
    )


@users_router.get("/me", response_model=UserResponse)
async def get_current_user_info(
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """
    Get current user information.
    Does NOT require X-Workspace-ID header, as this is how we discover it.
    """

    # Check if user is authenticated
    if not current_user or not current_user.user_id or current_user.user_id == "":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required"
        )
    
    try:
        user_keycloak_id = uuid.UUID(current_user.user_id) if isinstance(current_user.user_id, str) else current_user.user_id
        logger.info(f"Fetching /me for Keycloak user_id: {user_keycloak_id}")
    except Exception as e:
        logger.error(f"Error parsing user_id: {current_user.user_id}, error: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication token"
        )
    
    # Query user directly by Keycloak ID (User table is unique by keycloak_id)
    # Load workspace_role, master_role, and custom_role for complete authorization data
    try:
        from sqlalchemy.orm import joinedload
        result = await db.execute(
            select(User)
            .options(
                joinedload(User.workspace_role).joinedload(WorkspaceRole.master_role)
            )
            .where(User.keycloak_id == user_keycloak_id)
        )
        user = result.scalar_one_or_none()

        if not user:
            logger.warn(f"User with Keycloak ID {user_keycloak_id} not found in database.")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found in any workspace"
            )

        # Build workspace_role info for frontend authorization
        workspace_role_info = None
        if user.workspace_role and user.workspace_role.master_role:
            workspace_role_info = WorkspaceRoleInfo(
                id=user.workspace_role.id,
                master_role_id=user.workspace_role.master_role_id,
                master_role_name=user.workspace_role.master_role.name,
                is_system_role=user.workspace_role.is_system_role,
                custom_role_name=user.workspace_role.custom_role_name,
                custom_role_description=user.workspace_role.custom_role_description
            )

        # Fetch dynamic menu items based on user's workspace role permissions
        menu_items = []
        try:
            from backend.middleware.auth import get_user_menu_items
            logger.info(f"🔍 DEBUG: Fetching menu items for user {user.keycloak_id} (type: {type(user.keycloak_id)})")
            raw_menu_items = await get_user_menu_items(db, user.keycloak_id)  # Pass UUID directly, not string
            logger.info(f"🔍 DEBUG: Retrieved {len(raw_menu_items)} raw menu items")
            menu_items = [
                MenuItem(
                    id=item["id"],
                    name=item["name"],
                    display_name=item.get("display_name", item["name"].replace("_", " ").title()),
                    url_pattern=item["url_pattern"],
                    route=item.get("route", item["url_pattern"].replace("/api/v1/", "/").replace("/*", "") or "/"),
                    icon=item.get("icon"),
                    parent_id=item.get("parent_id"),
                    display_order=item["display_order"]
                )
                for item in raw_menu_items
            ]
            logger.info(f"🔍 DEBUG: Successfully converted {len(menu_items)} menu items for response")
        except Exception as menu_error:
            logger.error(f"🔍 DEBUG: Failed to fetch menu items for user {user.keycloak_id}: {menu_error}", exc_info=True)
            # Continue without menu items - better to return user data than fail completely

        return UserResponse(
            id=user.id,
            workspace_id=user.workspace_id,
            email=user.email,
            role=_resolve_user_role(user),
            workspace_role=workspace_role_info,  # PRIMARY (handles both system and custom roles)
            is_active=user.is_active,
            email_verified=False,
            created_at=user.created_at.isoformat(),
            menu_items=menu_items  # Dynamic menu based on permissions
        )
    except HTTPException:
        raise  # Re-raise HTTP exceptions
    except Exception as e:
        logger.error(f"Unexpected error in /me endpoint: {type(e).__name__}: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )


@users_router.get("/me/menu")
async def get_current_user_menu(
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """
    Get nested navigation menu tree for current user based on permissions.
    Structure: categories (Management, Agents & Schema, Analytics, Settings) as parents,
    permission items as children. Per plan: role → permission → menu.
    """
    # Check if user is authenticated
    if not current_user or not current_user.user_id or current_user.user_id == "":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required"
        )
    
    try:
        from backend.middleware.auth import get_user_menu_items, build_nested_menu_tree
        raw = await get_user_menu_items(db, current_user.user_id)
        tree = build_nested_menu_tree(raw)
        return {"menu": tree}
    except Exception as e:
        logger.error(f"Error fetching menu: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to fetch menu")


@users_router.get("/", response_model=list[UserResponse])
async def list_users(
    role_filter: Optional[str] = None,  # Filter by master_role_name: "workspace_admin", "workspace_user", etc.
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(require_any_permission(["user.read", "view_users"]))
):
    """
    List all users in workspace with complete workspace_role and menu_items data.

    Query Parameters:
    - role_filter: Optional filter by master_role_name ("workspace_admin", "workspace_user", etc.)

    Usage:
    - GET /users/ - All users
    - GET /users/?role_filter=workspace_user - Only workspace_user role users
    - GET /users/?role_filter=workspace_admin - Only workspace_admin role users
    """

    # Platform admins without workspace_id cannot list users
    if not current_user.workspace_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Workspace context required"
        )

    await set_workspace_context(db, current_user.workspace_id)

    workspace_id = uuid.UUID(current_user.workspace_id) if isinstance(current_user.workspace_id, str) else current_user.workspace_id

    # Get current user to check role (with workspace_role and master_role)
    from sqlalchemy.orm import joinedload

    current_user_stmt = (
        select(User)
        .options(
            joinedload(User.workspace_role).joinedload(WorkspaceRole.master_role)
        )
        .where(User.keycloak_id == current_user.user_id)
    )
    current_user_result = await db.execute(current_user_stmt)
    current_user_obj = current_user_result.scalar_one_or_none()

    # DEBUG: Log current user details
    logger.info(f"=== DEBUG list_users endpoint ===")
    logger.info(f"DEBUG - current_user.user_id: {current_user.user_id}")
    logger.info(f"DEBUG - current_user.workspace_id: {current_user.workspace_id}")
    logger.info(f"DEBUG - role_filter parameter: {role_filter}")
    if current_user_obj:
        logger.info(f"DEBUG - current_user_obj found: {current_user_obj.email}")
        if current_user_obj.workspace_role:
            logger.info(f"DEBUG - workspace_role exists: {current_user_obj.workspace_role.id}")
            if current_user_obj.workspace_role.master_role:
                logger.info(f"DEBUG - master_role exists: {current_user_obj.workspace_role.master_role.name}")
            else:
                logger.warning("DEBUG - master_role is None!")
        else:
            logger.warning("DEBUG - workspace_role is None!")
    else:
        logger.error("DEBUG - current_user_obj is None!")

    # Build base query with joins for filtering
    from sqlalchemy.orm import aliased

    # Use aliases to avoid duplicate joins
    UserWorkspaceRole = aliased(WorkspaceRole)
    UserMasterRole = aliased(MasterRole)

    # Build query with all necessary joins upfront
    query = (
        select(User)
        .join(UserWorkspaceRole, User.workspace_role_id == UserWorkspaceRole.id)
        .join(UserMasterRole, UserWorkspaceRole.master_role_id == UserMasterRole.id)
        .options(
            joinedload(User.workspace_role).joinedload(WorkspaceRole.master_role)
        )
    )

    # Determine filtering logic based on current user's role
    is_platform_admin = (
        current_user_obj and
        current_user_obj.workspace_role and
        current_user_obj.workspace_role.master_role and
        current_user_obj.workspace_role.master_role.name == "platform_admin"
    )
    
    is_consumer_admin = (
        current_user_obj and
        current_user_obj.workspace_role and
        current_user_obj.workspace_role.master_role and
        current_user_obj.workspace_role.master_role.name == "consumer_admin"
    )
    
    is_workspace_admin = (
        current_user_obj and
        current_user_obj.workspace_role and
        current_user_obj.workspace_role.master_role and
        current_user_obj.workspace_role.master_role.name == "workspace_admin"
    )

    logger.info(f"DEBUG - User role: platform_admin={is_platform_admin}, consumer_admin={is_consumer_admin}, workspace_admin={is_workspace_admin}")

    # Apply role-based filtering
    if is_platform_admin:
        # Platform admin sees ALL users across ALL workspaces
        # No workspace filtering needed
        logger.info("DEBUG - Platform admin: showing all users across all workspaces")
        pass  # No additional filtering
    elif is_consumer_admin:
        # Consumer admin sees users from their own workspace AND all child workspaces
        # For now, show users from current workspace (TODO: implement child workspace logic)
        logger.info("DEBUG - Consumer admin: showing users from current workspace")
        query = query.where(User.workspace_id == workspace_id)
    elif is_workspace_admin:
        # Workspace admin sees only users within their own workspace
        logger.info("DEBUG - Workspace admin: showing users from current workspace only")
        query = query.where(User.workspace_id == workspace_id)
    else:
        # Default case (workspace_user or custom roles): only see users in their workspace
        logger.info("DEBUG - Default case: showing users from current workspace only")
        query = query.where(User.workspace_id == workspace_id)

    # Apply role filter if specified
    if role_filter:
        query = query.where(UserMasterRole.name == role_filter)

    # DEBUG: Log the generated SQL query
    try:
        compiled_query = str(query.compile(compile_kwargs={"literal_binds": True}))
        logger.info(f"DEBUG - Generated SQL query:\n{compiled_query}")
    except Exception as e:
        logger.warning(f"DEBUG - Could not compile query: {e}")

    result = await db.execute(query)
    users = result.unique().scalars().all()

    logger.info(f"DEBUG - Users returned: {len(users)}")
    if users:
        for u in users:
            logger.info(f"DEBUG - User: {u.email}, workspace_role_id: {u.workspace_role_id}")
    logger.info(f"=== END DEBUG ===\n")

    # Merge with Keycloak Status
    from backend.services.profile.keycloak_client import keycloak_client_service as keycloak_client
    from backend.middleware.auth import get_user_menu_items

    response = []
    for u in users:
        # Get email verification status from Keycloak
        ev = False
        try:
            kc_user = keycloak_client.admin.get_user(str(u.keycloak_id))
            ev = kc_user.get('emailVerified', False)
        except:
            pass

        # Build workspace_role info
        workspace_role_info = None
        if u.workspace_role and u.workspace_role.master_role:
            workspace_role_info = WorkspaceRoleInfo(
                id=u.workspace_role.id,
                master_role_id=u.workspace_role.master_role_id,
                master_role_name=u.workspace_role.master_role.name,
                is_system_role=u.workspace_role.is_system_role,
                custom_role_name=u.workspace_role.custom_role_name,
                custom_role_description=u.workspace_role.custom_role_description
            )

        # Fetch menu items for this user
        menu_items = []
        try:
            raw_menu_items = await get_user_menu_items(db, str(u.keycloak_id))
            menu_items = [
                MenuItem(
                    id=item["id"],
                    name=item["name"],
                    display_name=item.get("display_name", item["name"].replace("_", " ").title()),
                    url_pattern=item["url_pattern"],
                    route=item.get("route", item["url_pattern"].replace("/api/v1/", "/").replace("/*", "") or "/"),
                    icon=item.get("icon"),
                    parent_id=item.get("parent_id"),
                    display_order=item["display_order"]
                )
                for item in raw_menu_items
            ]
        except Exception as menu_error:
            logger.warning(f"Failed to fetch menu items for user {u.keycloak_id}: {menu_error}")

        response.append(
            UserResponse(
                id=u.id,
                workspace_id=u.workspace_id,
                email=u.email,
                role=_resolve_user_role(u),
                workspace_role=workspace_role_info,
                is_active=u.is_active,
                email_verified=ev,
                created_at=u.created_at.isoformat(),
                menu_items=menu_items
            )
        )

    return response


class ResendVerificationRequest(BaseModel):
    email: EmailStr


@users_router.post("/resend-verification")
async def resend_verification_email(
    request: ResendVerificationRequest,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """
    Resend verification email to user
    Users can resend to themselves, admins can resend to any user in their workspace
    """
    from backend.services.administration.email_service import email_service
    
    # Check if user is requesting for themselves or is an admin
    is_admin = any(role in current_user.roles for role in ["platform_admin", "workspace_admin"])
    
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
    role: UserRole = UserRole.workspace_user
    workspace_role_id: Optional[uuid.UUID] = None  # Can be system or custom workspace_role


@users_router.post("/invite")
async def invite_user(
    request: InviteUserRequest,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(require_any_permission(["user.manage", "manage_users"]))
):
    """
    Invite a new user to the workspace
    Creates user in Keycloak and local DB, then sends invitation email
    """
    from backend.services.administration.email_service import email_service
    from backend.services.profile.keycloak_client import keycloak_client_service as keycloak_client
    
    if not current_user.workspace_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Workspace context required"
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
    workspace_uuid = uuid.UUID(current_user.workspace_id)

    # Find appropriate workspace_role for this workspace
    workspace_role_id_final = None
    role_id_value = None

    if request.workspace_role_id:
        # User is being assigned a specific workspace_role (custom or system)
        workspace_role_result = await db.execute(
            select(WorkspaceRole)
            .where(
                WorkspaceRole.id == request.workspace_role_id,
                WorkspaceRole.workspace_id == workspace_uuid
            )
        )
        workspace_role = workspace_role_result.scalar_one_or_none()
        if not workspace_role:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid workspace_role_id for this workspace"
            )
        workspace_role_id_final = workspace_role.id
        role_id_value = workspace_role.master_role_id
    else:
        # User is being assigned a system role - find the system workspace_role for this workspace
        # First get the master_role by name
        master_role_name = request.role.value  # workspace_user, workspace_admin, etc.
        master_role_result = await db.execute(
            select(MasterRole).where(MasterRole.name == master_role_name)
        )
        master_role = master_role_result.scalar_one_or_none()

        if not master_role:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Master role '{master_role_name}' not found"
            )

        # Find the workspace_role for this workspace + master_role
        workspace_role_result = await db.execute(
            select(WorkspaceRole)
            .where(
                WorkspaceRole.workspace_id == workspace_uuid,
                WorkspaceRole.master_role_id == master_role.id,
                WorkspaceRole.is_system_role == True
            )
        )
        workspace_role = workspace_role_result.scalar_one_or_none()

        if not workspace_role:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"System workspace_role not found for workspace. Please contact support."
            )

        workspace_role_id_final = workspace_role.id
        role_id_value = master_role.id

    # Create user with proper role references
    new_user = User(
        workspace_id=workspace_uuid,
        keycloak_id=kc_user_uuid,
        email=request.email,
        workspace_role_id=workspace_role_id_final,  # REQUIRED (workspace_role handles both system and custom roles)
        auth_role_id=role_id_value,  # LEGACY: master_role reference
        auth_role=request.role,  # Legacy enum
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
            workspace_id=new_user.workspace_id,
            email=new_user.email,
            role=_resolve_user_role(new_user),
            is_active=new_user.is_active,
            email_verified=False,
            created_at=new_user.created_at.isoformat()
        )
    }


class ResetPasswordRequest(BaseModel):
    email: EmailStr


@users_router.post("/reset-password")
async def request_password_reset(request: ResetPasswordRequest):
    """
    Send password reset email to user
    Public endpoint - anyone can request password reset
    """
    from backend.services.administration.email_service import email_service
    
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
    workspace_role_id: Optional[uuid.UUID] = None  # Can be system or custom workspace_role


@users_router.patch("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: uuid.UUID,
    request: UserUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(require_any_permission(["user.manage", "manage_users"]))
):
    """Update user properties (e.g. role)"""
    if not current_user.workspace_id:
        raise HTTPException(status_code=400, detail="Workspace context required")
    
    await set_workspace_context(db, current_user.workspace_id)
    
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    if request.role is not None:
        user.auth_role = request.role

    # Handle workspace_role_id (can be system or custom role)
    if request.workspace_role_id is not None:
        # Verify the workspace_role exists and belongs to this workspace
        workspace_role_result = await db.execute(
            select(WorkspaceRole).where(
                WorkspaceRole.id == request.workspace_role_id,
                WorkspaceRole.workspace_id == user.workspace_id
            )
        )
        workspace_role = workspace_role_result.scalar_one_or_none()
        if not workspace_role:
            raise HTTPException(status_code=400, detail="Invalid workspace_role_id for this workspace")

        user.workspace_role_id = request.workspace_role_id
        user.auth_role_id = workspace_role.master_role_id

    await db.commit()
    await db.refresh(user)
    
    return UserResponse(
        id=user.id,
        workspace_id=user.workspace_id,
        email=user.email,
        role=_resolve_user_role(user),
        is_active=user.is_active,
        email_verified=False, # We don't fetch KC status on update for speed
        created_at=user.created_at.isoformat()
    )


@users_router.post("/{user_id}/resend-invitation")
async def resend_user_invitation(
    user_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(require_any_permission(["user.manage", "manage_users"]))
):
    """Force resend invitation to an existing user"""
    from backend.services.administration.email_service import email_service
    
    if not current_user.workspace_id:
        raise HTTPException(status_code=400, detail="Workspace context required")
    
    await set_workspace_context(db, current_user.workspace_id)
    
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

