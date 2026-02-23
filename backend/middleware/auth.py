from fastapi import Depends, HTTPException, status, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
from pydantic import BaseModel
from typing import Optional, List
import logging
import uuid

from sqlalchemy.orm.strategy_options import joinedload
from backend.config import settings
from sqlalchemy.ext.asyncio import AsyncSession
from backend.database import get_db
from sqlalchemy import select
from backend.models import User

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

security = HTTPBearer()

class TokenData(BaseModel):
    user_id: str  # This will be the Keycloak ID (sub)
    workspace_id: Optional[str] = None
    email: Optional[str] = None
    preferred_username: Optional[str] = None
    roles: List[str] = []

# Import menu service
from backend.services.administration.menu_service import MenuService

# Application roles we care about
APP_ROLES = {
    "platform_admin",     # Realm role - Agent Builder owners
    "consumer_admin",     # Client role - App integrators
    "workspace_admin",       # Client role - Business owners
    "workspace_user",        # Client role - Employees (can have custom_role_id for additional permissions)
}

def verify_token(request: Request, raise_on_missing: bool = True) -> TokenData:
    # Try to get token from Authorization header first
    auth_header = request.headers.get("Authorization")
    token = None
    
    if auth_header and auth_header.startswith("Bearer "):
        token = auth_header.split(" ")[1]
    
    # Fallback to cookie if header is missing
    if not token:
        token = request.cookies.get("access_token")
        
    if not token:
        if raise_on_missing:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Authentication token missing",
                headers={"WWW-Authenticate": "Bearer"},
            )
        else:
            # Return empty TokenData for public endpoints
            return TokenData(user_id="", roles=[], email=None, preferred_username=None, workspace_id=None)
    
    
    try:
        # Decode token (signature verification skipped for dev speed, use verify_signature=True in prod)
        options = {
            "verify_signature": False,
            "verify_aud": False,
            "exp": True
        }
        
        payload = jwt.decode(token, key="", options=options)
        
        # Extract standard claims
        user_id = payload.get("sub")
        email = payload.get("email")
        preferred_username = payload.get("preferred_username")
        
        # --- ROLE EXTRACTION LOGIC ---
        all_roles = set()
        
        # 1. Realm Roles (platform_admin lives here)
        realm_access = payload.get("realm_access", {})
        if realm_access:
            all_roles.update(realm_access.get("roles", []))

        # 2. Client Roles (resource_access)
        resource_access = payload.get("resource_access", {})
        client_id = settings.keycloak_backend_client_id
        
        # Check specific client roles
        if client_id in resource_access:
            client_roles = resource_access[client_id].get("roles", [])
            all_roles.update(client_roles)
            
        # Also check 'account' roles if needed (though usually ignored for app logic)
        if "account" in resource_access:
             all_roles.update(resource_access["account"].get("roles", []))

        # 3. Filter to only APP_ROLES
        # We perform an intersection to keep only relevant roles
        # This prevents infrastructure roles (offline_access, uma_authorization) from polluting logic
        # However, we allow "platform_admin" if it comes from Realm roles
        
        final_roles = [r for r in all_roles if r in APP_ROLES]
        
        # Extended Logic: If 'platform_admin' is a realm role, we might want to keep it even if not in APP_ROLES?
        # No, "platform_admin" IS in APP_ROLES.
        
        # Debug logging to see what we found vs what we kept
        # logger.info(f"Raw Roles: {all_roles} -> Filtered: {final_roles}")

        # Workspace/Workspace handling
        workspace_id = request.headers.get("X-Workspace-ID")
        
        # Sanitize common frontend "null" strings
        if workspace_id in ("null", "undefined", "None", ""):
            workspace_id = None

        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token missing 'sub' claim",
                headers={"WWW-Authenticate": "Bearer"},
            )

        logger.info(f"Verified token for user_id: {user_id}")

        return TokenData(
            user_id=user_id,
            workspace_id=workspace_id,
            email=email,
            preferred_username=preferred_username,
            roles=list(final_roles) # Return as list
        )

    except JWTError as e:
        logger.error(f"JWT Validation Error: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    except Exception as e:
         logger.error(f"Token Verification Error: {e}")
         raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication failed",
            headers={"WWW-Authenticate": "Bearer"},
        )

async def get_current_user(
    request: Request,
    db: AsyncSession = Depends(get_db)
) -> TokenData:
    """
    Get the current user from the database and enhance TokenData with DB-specific roles.
    This implements the "Authorization" part properly.

    Updated for workspace-based role system:
    - Uses workspace_role_id to get user's role
    - Resolves to master_role for role name
    
    For public endpoints, we don't require a token and return empty user data.
    For private endpoints, we do require a token.
    """
    # For public endpoints, we don't require a token
    # For private endpoints, we do require a token
    # This is determined by the route dependencies
    token_data = verify_token(request, raise_on_missing=False)
    
    # If no token was provided, return empty user data
    if not token_data.user_id:
        return token_data
    # If no token was provided, return empty user data
    if not token_data.user_id:
        return token_data
        
    from backend.models import WorkspaceRole, MasterRole

    # Keycloak handled Authentication (we know WHO they are via token_data.user_id)
    # Now we handle Authorization (WHAT they can do permissions) via our DB

    # Platform admins might not exist in the workspace's user table, dealing with that edge case:
    if "platform_admin" in token_data.roles:
        # They are god-mode based on Keycloak role
        return token_data

    # For regular users/workspace admins, we must find them in the DB to know their specifics
    try:
        # Load user with their workspace_role relationship
        stmt = select(User).where(User.keycloak_id == token_data.user_id)
        result = await db.execute(stmt)
        db_user = result.scalars().first()

        if db_user:
            # Found user in DB! Get their workspace_role
            stmt = select(WorkspaceRole).where(WorkspaceRole.id == db_user.workspace_role_id)
            result = await db.execute(stmt)
            workspace_role = result.scalars().first()

            if workspace_role and workspace_role.master_role_id:
                # Get master_role for role name
                stmt = select(MasterRole).where(MasterRole.id == workspace_role.master_role_id)
                result = await db.execute(stmt)
                master_role = result.scalars().first()

                if master_role:
                    # Add role name to token_data if not present
                    if master_role.name not in token_data.roles:
                        token_data.roles.append(master_role.name)

            # Auto-fill workspace_id if missing from headers
            if not token_data.workspace_id and db_user.workspace_id:
                token_data.workspace_id = str(db_user.workspace_id)

            # Ensure they are accessing the workspace they belong to
            if token_data.workspace_id and db_user.workspace_id and str(db_user.workspace_id) != token_data.workspace_id:
                 # Unless they are platform admin (handled above), they shouldn't access other workspaces
                 # But maybe they belong to multiple? For now, simplistic 1-1 strict check
                 # Or maybe the token workspace_id is just what they *requested*
                 pass
        else:
            # User authenticated with Keycloak but not in our DB?
            # They might be a new user who needs onboarding OR access denied
            pass

    except Exception as e:
        logger.error(f"Error fetching user from DB: {e}")
        # Rollback transaction so session is clean for subsequent use
        if db:  # Check if db session exists before trying to rollback
            await db.rollback()
        # We don't fail hard here to allow /onboarding endpoints to work for new users

    return token_data

def require_role(role: str):
    def role_checker(current_user: TokenData = Depends(get_current_user)):
        if role not in current_user.roles and "platform_admin" not in current_user.roles:
             raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Operation requires {role} role"
            )
        return current_user
    return role_checker

def require_any_role(roles: List[str]):
    def role_checker(current_user: TokenData = Depends(get_current_user)):
        has_role = any(r in current_user.roles for r in roles)
        if not has_role and "platform_admin" not in current_user.roles:
             raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Operation requires one of roles: {roles}"
            )
        return current_user
    return role_checker


# ============================================================
# PERMISSION-BASED ACCESS CONTROL (NEW)
# ============================================================

# Permission matrix: which roles have which permissions
ROLE_PERMISSIONS = {
    "platform_admin": ["*"],  # All permissions
    "consumer_admin": [
        "view_workspaces", "manage_workspaces",
        "view_users", "manage_users", "manage_user_permissions",
        "invite_workspace_admin", "invite_workspace_user",
        "view_agents", "create_agent", "update_agent", "delete_agent", "execute_agent",
        "view_templates", "manage_templates",
        "view_schemas", "analyze_schema",
        "view_executions",
        "view_analytics",
        "view_roles", "manage_roles"
    ],
    "workspace_admin": [
        "view_users", "manage_users", "manage_user_permissions",
        "invite_workspace_user",
        "view_agents", "create_agent", "update_agent", "delete_agent", "execute_agent",
        "view_templates", "manage_templates",
        "view_schemas", "analyze_schema",
        "view_executions",
        "view_analytics",
        "view_roles", "manage_roles"
    ],
    "workspace_user": [
        # Base permissions - can be extended via custom_role_id
        "view_agents", "execute_agent",
        "view_schemas",
        "view_executions"
    ]
}


def has_permission(user_role: str, permission_name: str) -> bool:
    """
    Check if a role has a specific permission.
    Returns True if role has the permission.
    """
    if user_role == "platform_admin":
        return True  # Platform admin has all permissions

    role_perms = ROLE_PERMISSIONS.get(user_role, [])
    return permission_name in role_perms


async def get_user_permissions(db: AsyncSession, user_id: str, role: str = None) -> List[str]:
    """
    Get all permission codes/names for a user (uses permission service with Redis cache).
    """
    from backend.services.administration.permission_service import permission_service
    try:
        return await permission_service.get_permissions_for_user(db, user_id)
    except Exception as e:
        logger.error(f"Error fetching user permissions: {e}")
        return []


def require_permission(permission_code: str):
    """
    Dependency that checks if user has specific permission (code or name).
    Accepts resource.action (e.g., agent.create) or legacy name (e.g., create_agent).
    Returns 404 (not 403) for unauthorized access (security best practice).
    """
    async def permission_checker(
        current_user: TokenData = Depends(get_current_user),
        db: AsyncSession = Depends(get_db)
    ):
        user_permissions = await get_user_permissions(db, current_user.user_id)
        if "*" in user_permissions or permission_code in user_permissions:
            return current_user
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Not found"
        )

    return permission_checker


def require_any_permission(permission_codes: List[str]):
    """
    Dependency that checks if user has ANY of the specified permissions (codes or names).
    """
    async def permission_checker(
        current_user: TokenData = Depends(get_current_user),
        db: AsyncSession = Depends(get_db)
    ):
        user_permissions = await get_user_permissions(db, current_user.user_id)
        if "*" in user_permissions:
            return current_user
        if any(perm in user_permissions for perm in permission_codes):
            return current_user
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Not found"
        )

    return permission_checker


# ============================================================
# UUID ROLE SYSTEM HELPERS (NEW)
# ============================================================



def _url_to_frontend_route(url_pattern: str) -> str:
    """Derive frontend route from API url_pattern. e.g. /api/v1/workspaces -> /workspaces"""
    if not url_pattern or url_pattern in ("/", "#"):
        return "/"
    s = url_pattern.replace("/api/v1/", "").rstrip("/").replace("/*", "")
    return f"/{s}" if s else "/"


# Menu items that should never appear in navigation (stale/phantom DB entries)
_EXCLUDED_MENU_ITEMS = {"view_administration"}

# Canonical (url_pattern, frontend route) per menu item name.
# Overrides whatever the DB has stored, enforcing the "no category prefix" URL strategy.
_MENU_URL_CORRECTIONS: dict = {
    "view_dashboard":  ("/api/v1/dashboard",  "/dashboard"),
    "view_agents":     ("/api/v1/agents",     "/agents"),
    "view_templates":  ("/api/v1/templates",  "/templates"),
    "view_db_config":  ("/api/v1/db_config",  "/db_config"),
    "view_db_schema":  ("/api/v1/db_schema",  "/db_schema"),
    "view_api_key":    ("/api/v1/api_key",    "/api_key"),
    "view_consumers":  ("/api/v1/consumers",  "/consumers"),
    "view_workspaces": ("/api/v1/workspaces", "/workspaces"),
    "view_users":      ("/api/v1/users",      "/users"),
    "view_profile":    ("/api/v1/view",       "/view"),
    "manage_theme":    ("/api/v1/theme",      "/theme"),
}


async def get_user_menu_items(db: AsyncSession, user_id: str) -> List[dict]:
    """
    Get navigation menu items for user based on their workspace_role permissions.
    Returns FLAT structure with database-driven categories and items.
    """
    try:
        logger.info(f"Fetching menu items for user_id: {user_id}")

        # Use the menu service to get user menu items
        menu_items = await MenuService.get_user_menu_items(db, user_id)
        logger.info(f"MenuService returned {len(menu_items)} raw items for user: {user_id}")

        # Convert to the expected format
        flat_items = []
        for item in menu_items:
            name = item.get("name")

            # Drop phantom / stale items that should not appear in navigation
            if name in _EXCLUDED_MENU_ITEMS:
                continue

            # Apply canonical URL corrections (no category prefix strategy)
            if name in _MENU_URL_CORRECTIONS:
                url_pattern, route = _MENU_URL_CORRECTIONS[name]
            else:
                url_pattern = item.get("url_pattern")
                route = item.get("route") or _url_to_frontend_route(url_pattern)

            flat_items.append({
                "id": item.get("id"),
                "name": name,
                "display_name": item.get("display_name") or (name or "").replace("_", " ").title(),
                "url_pattern": url_pattern,
                "route": route,
                "icon": item.get("icon"),
                "parent_id": item.get("parent_id"),
                "display_order": item.get("sort_order"),
                "category": item.get("category_name"),
                "category_display_name": item.get("category_display_name"),
                "category_icon": item.get("category_icon"),
                "category_sort_order": item.get("category_sort_order"),
                "children": [],  # Will be populated in nested structure
            })

        logger.info(f"Converted to {len(flat_items)} flat items for user: {user_id}")
        logger.info(f"Sample flat items: {[{'name': item['name'], 'category': item['category']} for item in flat_items[:5]]}")

        return flat_items
    except Exception as e:
        logger.error(f"Error fetching user menu items for user_id {user_id}: {e}", exc_info=True)
        return []


def build_nested_menu_tree(flat_items: List[dict]) -> List[dict]:
    """
    Build nested menu tree from flat list.
    Groups by database-driven menu categories: each category becomes a parent with children.
    """
    # Group items by category
    by_category: dict = {}
    for item in flat_items:
        # Defensive: Check if required keys exist
        cat_key = item.get("category")
        if cat_key is None:
            continue  # Skip items without category
            
        if cat_key not in by_category:
            # Get category details defensively
            display_name = item.get("category_display_name", cat_key.title())
            icon = item.get("category_icon")
            sort_order = item.get("category_sort_order", 999)
            
            by_category[cat_key] = {
                "id": f"cat_{cat_key}",
                "name": cat_key,
                "display_name": display_name,
                "route": f"/{cat_key}",
                "icon": icon,
                "sort_order": sort_order,
                "children": [],
            }
        
        # Add item as child
        child = {k: v for k, v in item.items() if k not in ["category_display_name", "category_icon", "category_sort_order"]}
        child["parent_id"] = f"cat_{cat_key}"
        by_category[cat_key]["children"].append(child)

    # Build final result sorted by category sort order
    result = []
    for cat_key in sorted(by_category.keys(), key=lambda k: by_category[k]["sort_order"]):
        node = by_category[cat_key]
        # Sort children by their display order
        node["children"] = sorted(node["children"], key=lambda x: x.get("display_order", 0))
        result.append(node)
    
    return result


async def get_visible_roles(db: AsyncSession, user_id: str) -> List[dict]:
    """
    Get roles visible to the user based on hierarchy.

    Role visibility rules:
    - platform_admin: sees all 4 system roles + all custom roles
    - consumer_admin: sees consumer_admin, workspace_admin, workspace_user + custom roles in their workspace
    - workspace_admin: sees workspace_admin, workspace_user + custom roles in their workspace
    - workspace_user: sees only workspace_user

    Returns list of roles with:
    - id: Role UUID
    - name: Role name
    - display_name: User-friendly name
    - is_system_role: Boolean
    """
    from backend.models import User, MasterRole, WorkspaceRole

    try:
        # Get user
        stmt = select(User).where(User.keycloak_id == user_id)
        result = await db.execute(stmt)
        user = result.scalars().first()

        if not user:
            return []

        # Get user's workspace_role, then master_role
        stmt = select(WorkspaceRole).where(WorkspaceRole.id == user.workspace_role_id)
        result = await db.execute(stmt)
        workspace_role = result.scalars().first()
        if not workspace_role or not workspace_role.master_role_id:
            return []

        stmt = select(MasterRole).where(MasterRole.id == workspace_role.master_role_id)
        result = await db.execute(stmt)
        user_role = result.scalars().first()

        if not user_role:
            return []

        # Build query based on hierarchy
        if user_role.name == "platform_admin":
            # Platform admin sees ALL roles
            stmt = select(MasterRole).order_by(MasterRole.hierarchy_level)
        else:
            # Other roles see:
            # 1. System roles at or below their level
            # 2. Custom roles in their workspace
            stmt = (
                select(MasterRole)
                .where(
                    (
                        (MasterRole.is_system_role == True) &
                        (MasterRole.hierarchy_level >= user_role.hierarchy_level)
                    ) |
                    (
                        (MasterRole.is_system_role == False) &
                        (MasterRole.workspace_id == user.workspace_id)
                    )
                )
                .order_by(MasterRole.hierarchy_level, MasterRole.name)
            )

        result = await db.execute(stmt)
        visible_roles = result.scalars().all()

        return [
            {
                "id": str(role.id),
                "name": role.name,
                "display_name": role.display_name,
                "description": role.description,
                "is_system_role": role.is_system_role,
                "hierarchy_level": role.hierarchy_level
            }
            for role in visible_roles
        ]

    except Exception as e:
        logger.error(f"Error fetching visible roles: {e}")
        return []
