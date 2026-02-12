from fastapi import APIRouter, Depends, HTTPException, status, Response, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, EmailStr
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import httpx
from jose import jwt
from config import settings
from services.keycloak_client import keycloak_client
from database import get_db
from models import User, Tenant, MasterRole, WorkspaceRole, RolePermissionMenuMapping
import uuid
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

class TokenExchangeRequest(BaseModel):
    code: str
    redirect_uri: str
    code_verifier: str

@router.post("/callback")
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

@router.post("/refresh")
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

@router.post("/logout")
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
            
            if user_id and keycloak_client.admin:
                # This kills ALL active sessions for this user in Keycloak
                keycloak_client.admin.logout(user_id)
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
    role_name: str  # 'platform_admin', 'consumer_admin', 'tenant_admin', 'tenant_user'
    workspace_name: str  # Required for all except platform_admin


@router.post("/signup")
async def signup(
    request: SignupRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Public signup endpoint for CONSUMER_ADMIN ONLY.

    Flow:
    1. Validate role is consumer_admin
    2. Create tenant (workspace) for the consumer
    3. Create user in Keycloak with consumer_admin role
    4. Create 4 workspace_roles for the new tenant
    5. Copy permissions to workspace_roles
    6. Create user in database with workspace_role_id
    7. Return success with user info

    Signup Rules:
    - ✅ consumer_admin: Public signup allowed (creates new workspace)
    - ❌ platform_admin: Created internally by platform owners (not via signup)
    - ❌ tenant_admin: Created via invitation by consumer_admin
    - ❌ tenant_user: Created via invitation by consumer_admin or tenant_admin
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
        # tenant_admin, tenant_user = Created via invitation only
        if request.role_name != "consumer_admin":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Only consumer_admin can self-register. Platform admins are created internally. Tenant admins and users require invitation."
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

        # STEP 2: Create/Get tenant and workspace_roles
        tenant = None

        if request.role_name == "platform_admin":
            # Platform admins use a special "Platform" tenant
            # Check if it exists, create if not
            PLATFORM_TENANT_ID = uuid.UUID("00000000-0000-0000-0000-000000000000")

            stmt = select(Tenant).where(Tenant.id == PLATFORM_TENANT_ID)
            result = await db.execute(stmt)
            tenant = result.scalars().first()

            if not tenant:
                tenant = Tenant(
                    id=PLATFORM_TENANT_ID,
                    name="Platform",
                    slug="platform",
                    status="active",
                    plan_type="enterprise"
                )
                db.add(tenant)
                await db.flush()
                logger.info(f"Created special Platform tenant (ID: {PLATFORM_TENANT_ID})")
        else:
            # consumer_admin, tenant_admin, tenant_user need workspace_name
            if not request.workspace_name:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Workspace name required for this role"
                )

            # Generate unique slug
            slug = request.workspace_name.lower().replace(" ", "-").replace("_", "-")

            # Check if tenant already exists
            stmt = select(Tenant).where(Tenant.slug == slug)
            result = await db.execute(stmt)
            existing_tenant = result.scalars().first()

            if existing_tenant:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Workspace '{request.workspace_name}' already exists"
                )

            tenant = Tenant(
                name=request.workspace_name,
                slug=slug,
                status="active",
                plan_type="standard",  # Default plan
                consumer_id=None  # Will be set later for tenant_admin
            )
            db.add(tenant)
            await db.flush()  # Get tenant.id without committing
            logger.info(f"Created workspace: {tenant.name} (ID: {tenant.id})")

        # STEP 2.5: Create workspace_roles for this tenant (if not exists)
        # Every tenant needs 4 workspace_roles (one for each master_role)
        # Check if this is a NEW tenant (no workspace_roles exist yet)
        stmt = select(WorkspaceRole).where(
            WorkspaceRole.tenant_id == tenant.id,
            WorkspaceRole.is_system_role == True
        )
        result = await db.execute(stmt)
        existing_workspace_roles = result.scalars().all()

        is_new_tenant = len(existing_workspace_roles) == 0

        # Get all master roles
        stmt = select(MasterRole).order_by(MasterRole.hierarchy_level)
        result = await db.execute(stmt)
        all_master_roles = result.scalars().all()

        workspace_role_map = {}  # master_role_id -> workspace_role_id
        newly_created_workspace_roles = []

        for master_role in all_master_roles:
            # Check if workspace_role exists for this tenant + master_role
            stmt = select(WorkspaceRole).where(
                WorkspaceRole.tenant_id == tenant.id,
                WorkspaceRole.master_role_id == master_role.id,
                WorkspaceRole.is_system_role == True
            )
            result = await db.execute(stmt)
            workspace_role = result.scalars().first()

            if not workspace_role:
                # Create workspace_role
                workspace_role = WorkspaceRole(
                    tenant_id=tenant.id,
                    master_role_id=master_role.id,
                    is_system_role=True
                )
                db.add(workspace_role)
                await db.flush()
                newly_created_workspace_roles.append((workspace_role.id, master_role.id))
                logger.info(f"Created workspace_role: {master_role.name} for tenant {tenant.name}")

            workspace_role_map[master_role.id] = workspace_role.id

        # STEP 2.6: Copy permissions from master_roles to workspace_roles (for new tenant)
        if is_new_tenant and newly_created_workspace_roles:
            logger.info(f"Copying permissions for new tenant: {tenant.name}")

            # For each newly created workspace_role, copy permissions from a reference tenant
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
            kc_user_id_str = keycloak_client.create_user(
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

        # STEP 4: Assign role in Keycloak
        try:
            keycloak_client.assign_client_role(
                user_id=str(kc_user_uuid),
                client_id=settings.keycloak_backend_client_id,
                role_name=role.keycloak_role_name
            )
            logger.info(f"Assigned Keycloak role '{role.keycloak_role_name}' to user {request.email}")

        except Exception as e:
            # Rollback Keycloak user creation if role assignment fails
            try:
                keycloak_client.admin.delete_user(str(kc_user_uuid))
            except:
                pass
            await db.rollback()
            logger.error(f"Failed to assign Keycloak role: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to assign user role: {str(e)}"
            )

        # STEP 5: Create user in database with workspace_role_id
        new_user = User(
            keycloak_id=kc_user_uuid,
            email=request.email,
            name=request.name,
            role_id=role.id,  # LEGACY: Keep for backward compatibility
            workspace_role_id=user_workspace_role_id,  # PRIMARY: Workspace-based role
            tenant_id=tenant.id,  # All users have a tenant (including platform_admin)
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
                "tenant_id": str(tenant.id) if tenant else None,
                "workspace_name": tenant.name if tenant else None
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
