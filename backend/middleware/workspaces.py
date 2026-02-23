"""
Workspace isolation middleware
Enforces RLS by setting workspaces context before each request
"""

from fastapi import Request, HTTPException, status
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession
from backend.database import get_db, set_workspace_context
from backend.middleware.auth import TokenData, verify_token
import asyncio
from typing import Optional
from backend.models import Workspace, User, WorkspaceStatus
from sqlalchemy import select
import logging
import uuid as uuid_module

logger = logging.getLogger(__name__)


class workspaceIsolationMiddleware:
    """
    Middleware to enforce workspace isolation
    
    Flow:
    1. Extract JWT token
    2. Validate workspace_id from token
    3. Verify workspace exists and is active
    4. Verify user exists and belongs to workspace
    5. Set RLS context: SET app.current_workspace = '<workspace_id>'
    6. Process request
    7. Clear context (optional)
    
    CRITICAL: Never trust workspace_id from request body/params
    Always use workspace_id from JWT token
    """
    
    async def __call__(self, request: Request, call_next):
        # Debug logging
        logger.info(f"Workspace isolation middleware called for path: {request.url.path}")
        
        # Skip auth for health check and docs
        if request.url.path in ["/", "/health", "/docs", "/redoc", "/openapi.json"]:
            logger.info("Skipping middleware for root/health/docs")
            response = await call_next(request)
            return response
        
        # Skip auth for login/public endpoints
        if request.url.path.startswith("/api/v1/auth/"):
            logger.info("Skipping middleware for auth endpoints")
            response = await call_next(request)
            return response
        
        # Skip auth for public workspace and role endpoints
        full_path = request.url.path
        logger.info(f"Checking path: {full_path}")
        
        is_public_endpoint = (
            full_path.endswith("/workspaces/public") or
            "/roles/public/" in full_path or
            full_path == "/api/v1/workspaces/public" or
            "/api/v1/roles/public/" in full_path
        )
        
        if is_public_endpoint:
            logger.info(f"Skipping middleware for public endpoint: {full_path}")
            response = await call_next(request)
            return response
        
        try:
            # Get Authorization header manually
            auth_header = request.headers.get("Authorization")
            if not auth_header or not auth_header.startswith("Bearer "):
                logger.info(f"No valid authorization header for path {request.url.path}, passing to next middleware")
                # Don't raise exception here, let auth dependency handle it
                response = await call_next(request)
                return response
            
            # Check if workspace context is already set to avoid duplicate processing
            if hasattr(request.state, 'workspace_context_set') and request.state.workspace_context_set:
                logger.debug("Workspace context already set, skipping duplicate processing")
                response = await call_next(request)
                return response
            
            # Create a temporary request object to pass to verify_token
            from starlette.datastructures import Headers
            # Include X-Workspace-ID header if present
            temp_headers = {"authorization": auth_header}
            workspace_id_header = request.headers.get("X-Workspace-ID")
            if workspace_id_header:
                temp_headers["X-Workspace-ID"] = workspace_id_header
            
            temp_request = Request({
                "type": "http",
                "method": "GET",
                "headers": Headers(temp_headers).raw,
            })
            token_data: TokenData = verify_token(temp_request, raise_on_missing=True)
            
            # Attach token data to request state
            request.state.user_id = token_data.user_id
            request.state.workspace_id = token_data.workspace_id
            request.state.roles = token_data.roles
            
            # Mark that we're processing this request to prevent duplicate processing
            request.state.workspace_context_set = True
            
            # Special case: platform_admin creating/managing workspaces doesn't need workspace_id
            is_workspace_management = request.url.path.startswith("/api/v1/workspaces")
            is_platform_admin = "platform_admin" in token_data.roles
            
            if is_workspace_management and is_platform_admin and not token_data.workspace_id:
                # Platform admin managing workspaces - skip workspace validation
                logger.info(f"Platform admin {token_data.user_id} accessing workspace management")
                response = await call_next(request)
                return response
            
            # For all other requests, validate workspace and user
            # Use a single database session for all operations to avoid multiple transactions
            async for db in get_db():
                try:
                    # Auto-resolve workspace_id from DB when header is missing or invalid
                    if not token_data.workspace_id:
                        token_data.workspace_id = await self._resolve_workspace_id(db, token_data.user_id)

                    if token_data.workspace_id:
                        await self._validate_workspace_and_user(db, token_data)
                        await set_workspace_context(db, token_data.workspace_id)
                        # Commit the RLS context setting
                        await db.commit()
                    else:
                        # No workspace yet (e.g. fresh signup) — let endpoint handle it
                        logger.info(f"No workspace_id for user {token_data.user_id}, skipping RLS context")

                    request.state.workspace_id = token_data.workspace_id
                    response = await call_next(request)
                    return response
                except Exception as e:
                    # Rollback on any error
                    await db.rollback()
                    raise e

        except HTTPException as e:
            return JSONResponse(status_code=e.status_code, content={"detail": e.detail})
        except Exception as e:
            logger.error(f"Workspace middleware error [{type(e).__name__}]: {e}", exc_info=True)
            return JSONResponse(status_code=500, content={"detail": "Internal server error"})
    
    async def _resolve_workspace_id(self, db: AsyncSession, user_id: str) -> Optional[str]:
        """Look up workspace_id from the user record when header is missing."""
        try:
            user_keycloak_id = uuid_module.UUID(user_id)
            result = await db.execute(select(User).where(User.keycloak_id == user_keycloak_id))
            user = result.scalar_one_or_none()
            if user and user.workspace_id:
                return str(user.workspace_id)
        except Exception as e:
            logger.debug(f"Could not resolve workspace_id for user {user_id}: {e}")
        return None

    async def _validate_workspace_and_user(self, db: AsyncSession, token_data: TokenData):
        """
        Validate that:
        1. Workspace exists in database
        2. Workspace is active
        3. User exists in database
        4. User belongs to workspace
        5. User is active
        """
        # Check workspace — safely convert to UUID
        try:
            workspace_uuid = uuid_module.UUID(token_data.workspace_id) if isinstance(token_data.workspace_id, str) else token_data.workspace_id
        except (ValueError, AttributeError):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid workspace_id format: {token_data.workspace_id}"
            )
        workspace_result = await db.execute(
            select(Workspace).where(Workspace.id == workspace_uuid)
        )
        workspace = workspace_result.scalar_one_or_none()
        
        if not workspace:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Workspace {token_data.workspace_id} not found"
            )
        
        if workspace.status != WorkspaceStatus.active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Workspace {workspace.slug} is {workspace.status}"
            )
        
        # Check user
        user_keycloak_id = uuid_module.UUID(token_data.user_id) if isinstance(token_data.user_id, str) else token_data.user_id
        user_result = await db.execute(
            select(User).where(User.keycloak_id == user_keycloak_id)
        )
        user = user_result.scalar_one_or_none()
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"User {token_data.user_id} not found"
            )
        
        if user.workspace_id != workspace_uuid:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User does not belong to this workspace"
            )
        
        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User account is inactive"
            )
        
        logger.info(f"Validated workspace {workspace.slug} and user {user.email}")


# Create middleware instance
workspace_middleware = workspaceIsolationMiddleware()

