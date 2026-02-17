"""
Workspace isolation middleware
Enforces RLS by setting workspaces context before each request
"""

from fastapi import Request, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from backend.database import get_db, set_workspace_context
from backend.middleware.auth import TokenData, verify_token
import asyncio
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
            full_path.endswith("/administration/workspaces/public") or 
            "/administration/roles/public/" in full_path or
            full_path == "/api/v1/administration/workspaces/public" or
            "/api/v1/administration/roles/public/" in full_path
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
            
            # Create a temporary request object to pass to verify_token
            from starlette.datastructures import Headers
            temp_request = Request({
                "type": "http",
                "method": "GET",
                "headers": Headers({"authorization": auth_header}).raw,
            })
            token_data: TokenData = verify_token(temp_request, raise_on_missing=True)
            
            # Attach token data to request state
            request.state.user_id = token_data.user_id
            request.state.workspace_id = token_data.workspace_id
            request.state.roles = token_data.roles
            
            # Special case: platform_admin creating/managing workspaces doesn't need workspace_id
            is_workspace_management = request.url.path.startswith("/api/v1/workspaces")
            is_platform_admin = "platform_admin" in token_data.roles
            
            if is_workspace_management and is_platform_admin and not token_data.workspace_id:
                # Platform admin managing workspaces - skip workspace validation
                logger.info(f"Platform admin {token_data.user_id} accessing workspace management")
                response = await call_next(request)
                return response
            
            # For all other requests, validate workspace and user
            async for db in get_db():
                await self._validate_workspace_and_user(db, token_data)
                
                # Set RLS context
                await set_workspace_context(db, token_data.workspace_id)
                
                # Process request
                response = await call_next(request)
                
                return response
                
        except HTTPException:
            raise
        except Exception as e:
            if "workspace_id" in locals() or hasattr(request.state, 'workspace_id'):
                logger.error(f"Workspace isolation middleware error for workspace {getattr(request.state, 'workspace_id', 'unknown')}: {e}")
            else:
                logger.error(f"Workspace isolation middleware error: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Internal server error"
            )
    
    async def _validate_workspace_and_user(self, db: AsyncSession, token_data: TokenData):
        """
        Validate that:
        1. Workspace exists in database
        2. Workspace is active
        3. User exists in database
        4. User belongs to workspace
        5. User is active
        """
        # Check workspace
        workspace_uuid = uuid_module.UUID(token_data.workspace_id) if isinstance(token_data.workspace_id, str) else token_data.workspace_id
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

