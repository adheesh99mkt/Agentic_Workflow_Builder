from fastapi import APIRouter, Depends, HTTPException, status, Response, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, EmailStr
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import httpx
from jose import jwt
from backend.config import settings
from backend.services.profile.keycloak_client import keycloak_client_service
from backend.database import get_db
from backend.models import User, Workspace, MasterRole, WorkspaceRole, RolePermissionMenuMapping, UserRole
import uuid
import logging

logger = logging.getLogger(__name__)

auth_router = APIRouter(prefix="/auth", tags=["auth"])

class TokenExchangeRequest(BaseModel):
    code: str
    redirect_uri: str
    code_verifier: str

@auth_router.post("/callback")
async def auth_callback(payload: TokenExchangeRequest, response: Response):
    """
    Exchanges OIDC authorization code for access tokens and sets secure cookies.
    """
    token_url = f"{settings.keycloak_url}/realms/{settings.keycloak_realm}/protocol/openid-connect/token"
    
    data = {
        "grant_type": "authorization_code",
        "client_id": settings.keycloak_frontend_client_id,
        "code": payload.code,
        "redirect_uri": payload.redirect_uri,
        "code_verifier": payload.code_verifier
    }
    
    async with httpx.AsyncClient() as client:
        kc_response = await client.post(
            token_url,
            data=data,
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        
    if kc_response.status_code != 200:
        error_msg = kc_response.text
        logger.error(f"Keycloak token exchange failed: {error_msg}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Failed to exchange authorization code: {error_msg}"
        )
    
    tokens = kc_response.json()
    
    # Set Secure, HttpOnly Cookies
    # Note: In production, Secure=True and SameSite='Strict' or 'Lax'
    # For local dev, we might need relaxed settings if using different ports
    response.set_cookie(
        key="access_token",
        value=tokens["access_token"],
        httponly=True,
        max_age=tokens["expires_in"],
        samesite="lax",
        secure=False,  # Set to True in production with HTTPS
        path="/"
    )

    if "id_token" in tokens:
        response.set_cookie(
            key="id_token",
            value=tokens["id_token"],
            httponly=False, # We need JS to read this for Logout Hint
            max_age=tokens["expires_in"],
            samesite="lax",
            secure=False,
            path="/"
        )
    
    if "refresh_token" in tokens:
        response.set_cookie(
            key="refresh_token",
            value=tokens["refresh_token"],
            httponly=True,
            max_age=tokens.get("refresh_expires_in", 3600),
            samesite="lax",
            secure=False,
            path="/"
        )
        
    return {
        "status": "authenticated", 
        "expires_in": tokens["expires_in"],
        "id_token": tokens.get("id_token")
    }

@auth_router.post("/refresh")
async def refresh_token(request: Request, response: Response):
    """
    Refreshes the access token using the refresh token from cookies.
    """
    refresh_token_value = request.cookies.get("refresh_token")
    
    if not refresh_token_value:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="No refresh token available"
        )
    
    token_url = f"{settings.keycloak_url}/realms/{settings.keycloak_realm}/protocol/openid-connect/token"
    
    data = {
        "grant_type": "refresh_token",
        "client_id": settings.keycloak_frontend_client_id,
        "refresh_token": refresh_token_value
    }
    
    async with httpx.AsyncClient() as client:
        kc_response = await client.post(
            token_url,
            data=data,
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
    
    if kc_response.status_code != 200:
        error_msg = kc_response.text
        logger.error(f"Token refresh failed: {error_msg}")
        # Clear invalid cookies
        response.delete_cookie(key="access_token", path="/")
        response.delete_cookie(key="refresh_token", path="/")
        response.delete_cookie(key="id_token", path="/")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Failed to refresh token"
        )
    
    tokens = kc_response.json()
    
    # Update cookies with new tokens
    response.set_cookie(
        key="access_token",
        value=tokens["access_token"],
        httponly=True,
        max_age=tokens["expires_in"],
        samesite="lax",
        secure=False,
        path="/"
    )
    
    if "id_token" in tokens:
        response.set_cookie(
            key="id_token",
            value=tokens["id_token"],
            httponly=False,
            max_age=tokens["expires_in"],
            samesite="lax",
            secure=False,
            path="/"
        )
    
    if "refresh_token" in tokens:
        response.set_cookie(
            key="refresh_token",
            value=tokens["refresh_token"],
            httponly=True,
            max_age=tokens.get("refresh_expires_in", 3600),
            samesite="lax",
            secure=False,
            path="/"
        )
    
    return {
        "status": "refreshed",
        "expires_in": tokens["expires_in"]
    }

@auth_router.post("/logout")
async def logout(request: Request, response: Response):
    """
    Clears local cookies and attempts to terminate the Keycloak session server-side.
    """
    # 1. Attempt Server-Side Logout via Admin API
    access_token = request.cookies.get("access_token")
    if access_token:
        try:
            # Decode the token (without verification) just to get the 'sub' (User ID)
            # This is safe because we are just using it as a hint for the Admin API
            claims = jwt.get_unverified_claims(access_token)
            user_id = claims.get("sub")
            
            if user_id and keycloak_client_service.admin:
                # This kills ALL active sessions for this user in Keycloak
                keycloak_client_service.admin.logout(user_id)
                logger.info(f"Keycloak server-side logout triggered for user: {user_id}")
        except Exception as e:
            logger.warning(f"Failed to trigger server-side logout: {e}")

    # 2. Clear application cookies
    response.delete_cookie(key="access_token", path="/")
    response.delete_cookie(key="refresh_token", path="/")
    response.delete_cookie(key="id_token", path="/")

    return {"status": "logged_out"}


# ============================================================
# SIGNUP / REGISTRATION (UUID-Based Role System)
# ============================================================

class SignupRequest(BaseModel):
    email: EmailStr
    password: str
    name: str
    role_name: str  # 'platform_admin', 'consumer_admin', 'workspace_admin', 'workspace_user'
    workspace_name: str  # Required for all except platform_admin


@auth_router.post("/signup")
async def signup(
    request: SignupRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Public signup endpoint for CONSUMER_ADMIN ONLY.

    Flow:
    1. Validate role is consumer_admin
    2. Create workspace (workspace) for the consumer
    3. Create user in Keycloak with consumer_admin role
    4. Create 4 workspace_roles for the new workspace
    5. Copy permissions to workspace_roles
    6. Create user in database with workspace_role_id
    7. Return success with user info

    Signup Rules:
    - ✅ consumer_admin: Public signup allowed (creates new workspace)
    - ❌ platform_admin: Created internally by platform owners (not via signup)
    - ❌ workspace_admin: Created via invitation by consumer_admin
    - ❌ workspace_user: Created via invitation by consumer_admin or workspace_admin
    """

    try:
        # STEP 1: Validate role exists
        stmt = select(MasterRole).where(MasterRole.name == request.role_name)
        result = await db.execute(stmt)
        role = result.scalars().first()

        if not role:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid role: {request.role_name}"
            )

        # Validate public signup rules
        # IMPORTANT: Only consumer_admin can use public signup
        # platform_admin = Created internally (by us, the platform owners)
        # workspace_admin, workspace_user = Created via invitation only
        if request.role_name != "consumer_admin":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Only consumer_admin can self-register. Platform admins are created internally. Workspace admins and users require invitation."
            )

        # Check if user already exists
        stmt = select(User).where(User.email == request.email)
        result = await db.execute(stmt)
        existing_user = result.scalars().first()

        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User with this email already exists"
            )

        # STEP 2: Create/Get workspace and workspace_roles
        workspace = None

        if request.role_name == "platform_admin":
            # Platform admins use a special "Platform" workspace
            # Check if it exists, create if not
            PLATFORM_TENANT_ID = uuid.UUID("00000000-0000-0000-0000-000000000000")

            stmt = select(Workspace).where(Workspace.id == PLATFORM_TENANT_ID)
            result = await db.execute(stmt)
            workspace = result.scalars().first()

            if not workspace:
                workspace = Workspace(
                    id=PLATFORM_TENANT_ID,
                    name="SGS",
                    slug="sgs",
                    status="active",
                    plan_type="enterprise"
                )
                db.add(workspace)
                await db.flush()
                logger.info(f"Created special Platform workspace (ID: {PLATFORM_TENANT_ID})")
        else:
            # consumer_admin, workspace_admin, workspace_user need workspace_name
            if not request.workspace_name:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Workspace name required for this role"
                )

            # Generate unique slug
            slug = request.workspace_name.lower().replace(" ", "-").replace("_", "-")

            # Check if workspace already exists
            stmt = select(Workspace).where(Workspace.slug == slug)
            result = await db.execute(stmt)
            existing_workspace = result.scalars().first()

            if existing_workspace:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Workspace '{request.workspace_name}' already exists"
                )

            workspace = Workspace(
                name=request.workspace_name,
                slug=slug,
                status="active",
                plan_type="standard",  # Default plan
                consumer_id=None  # Will be set later for workspace_admin
            )
            db.add(workspace)
            await db.flush()  # Get workspace.id without committing
            logger.info(f"Created workspace: {workspace.name} (ID: {workspace.id})")

        # STEP 2.5: Create workspace_roles for this workspace (if not exists)
        # Every workspace needs 4 workspace_roles (one for each master_role)
        # Check if this is a NEW workspace (no workspace_roles exist yet)
        stmt = select(WorkspaceRole).where(
            WorkspaceRole.workspace_id == workspace.id,
            WorkspaceRole.is_system_role == True
        )
        result = await db.execute(stmt)
        existing_workspace_roles = result.scalars().all()

        is_new_workspace = len(existing_workspace_roles) == 0

        # Get all master roles
        stmt = select(MasterRole).order_by(MasterRole.hierarchy_level)
        result = await db.execute(stmt)
        all_master_roles = result.scalars().all()

        workspace_role_map = {}  # master_role_id -> workspace_role_id
        newly_created_workspace_roles = []

        for master_role in all_master_roles:
            # Check if workspace_role exists for this workspace + master_role
            stmt = select(WorkspaceRole).where(
                WorkspaceRole.workspace_id == workspace.id,
                WorkspaceRole.master_role_id == master_role.id,
                WorkspaceRole.is_system_role == True
            )
            result = await db.execute(stmt)
            workspace_role = result.scalars().first()

            if not workspace_role:
                # Create workspace_role
                workspace_role = WorkspaceRole(
                    workspace_id=workspace.id,
                    master_role_id=master_role.id,
                    is_system_role=True
                )
                db.add(workspace_role)
                await db.flush()
                newly_created_workspace_roles.append((workspace_role.id, master_role.id))
                logger.info(f"Created workspace_role: {master_role.name} for workspace {workspace.name}")

            workspace_role_map[master_role.id] = workspace_role.id

        # STEP 2.6: Copy permissions from master_roles to workspace_roles (for new workspace)
        if is_new_workspace and newly_created_workspace_roles:
            logger.info(f"Copying permissions for new workspace: {workspace.name}")

            # For each newly created workspace_role, copy permissions from a reference workspace
            # (We need to get permissions from existing workspace_roles that reference the same master_role)
            for new_workspace_role_id, master_role_id in newly_created_workspace_roles:
                # Find ANY existing workspace_role with the same master_role_id
                stmt = select(WorkspaceRole).where(
                    WorkspaceRole.master_role_id == master_role_id,
                    WorkspaceRole.is_system_role == True,
                    WorkspaceRole.id != new_workspace_role_id  # Exclude the one we just created
                ).limit(1)
                result = await db.execute(stmt)
                reference_workspace_role = result.scalars().first()

                if reference_workspace_role:
                    # Copy permissions from reference workspace_role
                    stmt = select(RolePermissionMenuMapping.permission_id).where(
                        RolePermissionMenuMapping.workspace_role_id == reference_workspace_role.id
                    )
                    result = await db.execute(stmt)
                    permission_ids = [row[0] for row in result.fetchall()]

                    for perm_id in permission_ids:
                        mapping = RolePermissionMenuMapping(
                            workspace_role_id=new_workspace_role_id,
                            permission_id=perm_id
                        )
                        db.add(mapping)

                    logger.info(f"Copied {len(permission_ids)} permissions to new workspace_role")

        # Get the workspace_role_id for the user's role
        user_workspace_role_id = workspace_role_map.get(role.id)

        if not user_workspace_role_id:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to create workspace role"
            )

        # STEP 3: Create user in Keycloak
        try:
            kc_user_id_str = keycloak_client_service.create_user(
                email=request.email,
                password=request.password,
                first_name=request.name.split()[0] if request.name else "",
                last_name=" ".join(request.name.split()[1:]) if len(request.name.split()) > 1 else ""
            )
            kc_user_uuid = uuid.UUID(kc_user_id_str)
            logger.info(f"Created Keycloak user: {request.email} (ID: {kc_user_uuid})")

        except Exception as e:
            await db.rollback()
            logger.error(f"Failed to create Keycloak user: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to create user account: {str(e)}"
            )

        # STEP 4: Assign role in Keycloak (Mandatory - exactly one client role)
        try:
            # Validate that the role is one of the allowed client roles
            allowed_client_roles = ['consumer_admin', 'workspace_admin', 'workspace_user']
            if role.keycloak_role_name not in allowed_client_roles:
                raise ValueError(f"Invalid client role: {role.keycloak_role_name}. Must be one of: {allowed_client_roles}")
            
            # Assign the client role from backend-client in ai-platform realm
            role_assigned = keycloak_client_service.assign_client_role(
                user_id=str(kc_user_uuid),
                role_name=role.keycloak_role_name
            )
            
            if not role_assigned:
                raise Exception(f"Failed to assign client role '{role.keycloak_role_name}'")
                
            logger.info(f"✅ Assigned mandatory client role '{role.keycloak_role_name}' from '{settings.keycloak_backend_client_id}' to user {request.email} in realm '{settings.keycloak_realm}'")

        except Exception as e:
            # Rollback Keycloak user creation if role assignment fails
            try:
                keycloak_client_service.admin.delete_user(str(kc_user_uuid))
            except:
                pass
            await db.rollback()
            logger.error(f"❌ Failed to assign mandatory Keycloak client role: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to assign mandatory user role: {str(e)}"
            )

        # STEP 5: Create user in database with workspace_role_id
        auth_role_enum = getattr(UserRole, role.name, None) if role.name else None
        new_user = User(
            keycloak_id=kc_user_uuid,
            email=request.email,
            name=request.name,
            auth_role_id=role.id,  # LEGACY: master_role reference
            auth_role=auth_role_enum,  # LEGACY: enum for compatibility
            workspace_role_id=user_workspace_role_id,  # PRIMARY: Workspace-based role
            workspace_id=workspace.id,  # All users have a workspace (including platform_admin)
            is_active=True
        )

        db.add(new_user)
        await db.commit()
        await db.refresh(new_user)

        logger.info(f"User signup successful: {new_user.email} (Role: {request.role_name})")

        # STEP 6: Return success
        return {
            "message": "Signup successful",
            "user": {
                "id": str(new_user.id),
                "email": new_user.email,
                "name": new_user.name,
                "role": request.role_name,
                "workspace_id": str(workspace.id) if workspace else None,
                "workspace_name": workspace.name if workspace else None
            }
        }

    except HTTPException:
        raise  # Re-raise HTTP exceptions
    except Exception as e:
        await db.rollback()
        logger.error(f"Signup failed: {type(e).__name__}: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Signup failed: {str(e)}"
        )
