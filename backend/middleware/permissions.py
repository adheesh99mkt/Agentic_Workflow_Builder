"""
URL-Based Permission Checking Middleware

This middleware intercepts ALL requests and validates that the user has
permission to access the requested URL pattern.

Returns 404 (NOT 403) for unauthorized access to maintain security by
obscuring the existence of protected resources.
"""

from fastapi import Request, HTTPException, status
from fastapi.responses import JSONResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_db
from models import User, WorkspaceRole, MasterRole, MasterPermissionMenu, RolePermissionMenuMapping
from jose import jwt, JWTError
from config import settings
import logging
import re
from typing import Optional

logger = logging.getLogger(__name__)


def extract_token_from_request(request: Request) -> Optional[str]:
    """
    Extract JWT token from request (header or cookie).

    Checks:
    1. Authorization header (Bearer token)
    2. Cookie (access_token)

    Returns:
        Token string if found, None otherwise
    """
    # Check Authorization header
    auth_header = request.headers.get("Authorization")
    if auth_header and auth_header.startswith("Bearer "):
        return auth_header.split(" ")[1]

    # Check cookie
    token = request.cookies.get("access_token")
    if token:
        return token

    return None


def verify_and_extract_user_id(token: str) -> Optional[str]:
    """
    Verify JWT token and extract user_id (sub claim).

    Returns:
        Keycloak user_id if valid, None otherwise
    """
    try:
        # Decode JWT token using Keycloak public key
        payload = jwt.decode(
            token,
            settings.keycloak_public_key,
            algorithms=["RS256"],
            audience="account"
        )

        # Extract user_id (sub claim)
        user_id = payload.get("sub")
        return user_id

    except JWTError as e:
        logger.debug(f"JWT verification failed: {e}")
        return None
    except Exception as e:
        logger.error(f"Token verification error: {e}")
        return None


# ============================================================
# EXCLUDED PATHS (No permission check)
# ============================================================

EXCLUDED_PATHS = [
    "/",
    "/health",
    "/docs",
    "/openapi.json",
    "/redoc",
    "/api/v1/auth/login",
    "/api/v1/auth/callback",
    "/api/v1/auth/signup",
    "/api/v1/auth/logout",
    "/api/v1/auth/token",
    "/api/v1/auth/refresh",
    "/api/v1/users/me",  # User info endpoint (needed for auth discovery)
    "/api/v1/roles/permissions/me",  # User permissions endpoint
    "/api/v1/roles/menu",  # User menu endpoint
]

EXCLUDED_PATH_PREFIXES = [
    "/static/",
    "/assets/",
]


def should_check_permission(path: str) -> bool:
    """
    Determine if a path should be checked for permissions.

    Returns:
        False if path is excluded (public), True if permission check required
    """
    # Exact match exclusions
    if path in EXCLUDED_PATHS:
        return False

    # Prefix match exclusions
    for prefix in EXCLUDED_PATH_PREFIXES:
        if path.startswith(prefix):
            return False

    return True


def url_pattern_matches(pattern: str, path: str, method: str, request_method: str) -> bool:
    """
    Check if a URL pattern matches the request path and method.

    Supports:
    - Exact matches: /api/v1/users
    - Wildcard suffix: /api/v1/users/*
    - Method matching: GET, POST, PUT, DELETE, ALL

    Args:
        pattern: URL pattern from permission (e.g., "/api/v1/users/*")
        path: Request path (e.g., "/api/v1/users/123")
        method: HTTP method from permission (e.g., "GET", "ALL")
        request_method: HTTP method from request (e.g., "GET")

    Returns:
        True if pattern matches, False otherwise
    """
    # Method check
    if method != "ALL" and method != request_method:
        return False

    # Exact match
    if pattern == path:
        return True

    # Wildcard match (e.g., /api/v1/users/* matches /api/v1/users/123)
    if pattern.endswith("/*"):
        prefix = pattern[:-2]  # Remove /*
        if path.startswith(prefix + "/") or path == prefix:
            return True

    # Regex pattern match (for more complex patterns)
    # Convert wildcard pattern to regex
    regex_pattern = pattern.replace("/*", "/.*").replace("*", ".*")
    regex_pattern = f"^{regex_pattern}$"

    try:
        if re.match(regex_pattern, path):
            return True
    except re.error:
        logger.warning(f"Invalid regex pattern: {regex_pattern}")

    return False


async def get_user_permissions_for_url_check(db: AsyncSession, keycloak_id: str) -> list[str]:
    """
    Get user's permissions for URL checking.

    Returns list of permission names the user has.
    Platform admins get ["*"] (all permissions).
    """
    try:
        # Get user
        stmt = select(User).where(User.keycloak_id == keycloak_id)
        result = await db.execute(stmt)
        user = result.scalars().first()

        if not user:
            return []

        # Get workspace_role
        stmt = select(WorkspaceRole).where(WorkspaceRole.id == user.workspace_role_id)
        result = await db.execute(stmt)
        workspace_role = result.scalars().first()

        if not workspace_role:
            return []

        # Check if platform_admin
        if workspace_role.master_role_id:
            stmt = select(MasterRole).where(MasterRole.id == workspace_role.master_role_id)
            result = await db.execute(stmt)
            master_role = result.scalars().first()

            # Platform admin has ALL permissions
            if master_role and master_role.name == "platform_admin":
                return ["*"]

        # Get permissions from role_permission_menu_mapping
        stmt = (
            select(MasterPermissionMenu.name)
            .join(RolePermissionMenuMapping)
            .where(RolePermissionMenuMapping.workspace_role_id == workspace_role.id)
        )
        result = await db.execute(stmt)
        permissions = [row[0] for row in result.fetchall()]

        return permissions

    except Exception as e:
        logger.error(f"Error getting user permissions for URL check: {e}")
        return []


async def check_url_permission(
    db: AsyncSession,
    keycloak_id: str,
    path: str,
    method: str
) -> bool:
    """
    Check if user has permission to access the given URL.

    Args:
        db: Database session
        keycloak_id: User's Keycloak ID
        path: Request path (e.g., "/api/v1/users/123")
        method: HTTP method (e.g., "GET")

    Returns:
        True if user has permission, False otherwise
    """
    try:
        # Get user's permissions
        user_permissions = await get_user_permissions_for_url_check(db, keycloak_id)

        # Platform admin has all permissions
        if "*" in user_permissions:
            return True

        # Find matching permission in master_permission_menu
        stmt = select(MasterPermissionMenu).where(
            MasterPermissionMenu.name.in_(user_permissions)
        )
        result = await db.execute(stmt)
        user_permission_objects = result.scalars().all()

        # Check if any of user's permissions match the requested URL
        for perm in user_permission_objects:
            if url_pattern_matches(perm.url_pattern, path, perm.http_method, method):
                logger.debug(f"Permission match: {perm.name} allows {method} {path}")
                return True

        # No matching permission found
        logger.warning(f"Permission denied: User {keycloak_id} tried to access {method} {path}")
        return False

    except Exception as e:
        logger.error(f"Error checking URL permission: {e}")
        return False


async def permission_middleware(request: Request, call_next):
    """
    FastAPI middleware that checks URL-based permissions.

    Flow:
    1. Check if path requires permission (exclude public paths)
    2. Extract user from token (if any)
    3. Check if user has permission for the URL pattern
    4. Return 404 if unauthorized (NOT 403, for security)
    5. Allow request if authorized
    """
    path = request.url.path
    method = request.method

    # Skip permission check for excluded paths
    if not should_check_permission(path):
        response = await call_next(request)
        return response

    # Extract and verify JWT token
    token = extract_token_from_request(request)

    if not token:
        # No token - let auth dependency handle it (will return 401)
        response = await call_next(request)
        return response

    # Verify token and extract user_id
    keycloak_id = verify_and_extract_user_id(token)

    if not keycloak_id:
        # Invalid token - let auth dependency handle it (will return 401)
        response = await call_next(request)
        return response

    # Get database session
    db_gen = get_db()
    db: AsyncSession = await anext(db_gen)

    try:
        # Check permission
        has_permission = await check_url_permission(db, keycloak_id, path, method)

        if not has_permission:
            # Return 404 (NOT 403) to hide existence of protected resources
            logger.warning(f"Access denied (404): {method} {path} for user {keycloak_id}")
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content={"detail": "Not found"}
            )

        # Permission granted - proceed with request
        response = await call_next(request)
        return response

    finally:
        await db.close()
