"""
Tenant isolation middleware
Enforces RLS by setting tenant context before each request
"""

from fastapi import Request, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_db, set_tenant_context
from middleware.auth import verify_token, TokenData
from models import Tenant, User, TenantStatus
from sqlalchemy import select
import logging
import uuid as uuid_module

logger = logging.getLogger(__name__)


class TenantIsolationMiddleware:
    """
    Middleware to enforce tenant isolation
    
    Flow:
    1. Extract JWT token
    2. Validate tenant_id from token
    3. Verify tenant exists and is active
    4. Verify user exists and belongs to tenant
    5. Set RLS context: SET app.current_tenant = '<tenant_id>'
    6. Process request
    7. Clear context (optional)
    
    CRITICAL: Never trust tenant_id from request body/params
    Always use tenant_id from JWT token
    """
    
    async def __call__(self, request: Request, call_next):
        # Skip auth for health check and docs
        if request.url.path in ["/health", "/docs", "/redoc", "/openapi.json"]:
            return await call_next(request)
        
        # Skip auth for login/public endpoints
        if request.url.path.startswith("/api/v1/auth/"):
            return await call_next(request)
        
        try:
            # Get token data
            credentials = await security.get_credentials(request)
            if not credentials:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Missing authorization header"
                )
            
            token_data: TokenData = await verify_token(credentials)
            
            # Attach token data to request state
            request.state.user_id = token_data.user_id
            request.state.tenant_id = token_data.tenant_id
            request.state.roles = token_data.roles
            
            # Special case: platform_admin creating/managing tenants doesn't need tenant_id
            is_tenant_management = request.url.path.startswith("/api/v1/tenants")
            is_platform_admin = "platform_admin" in token_data.roles
            
            if is_tenant_management and is_platform_admin and not token_data.tenant_id:
                # Platform admin managing tenants - skip tenant validation
                logger.info(f"Platform admin {token_data.user_id} accessing tenant management")
                response = await call_next(request)
                return response
            
            # For all other requests, validate tenant and user
            async for db in get_db():
                await self._validate_tenant_and_user(db, token_data)
                
                # Set RLS context
                await set_tenant_context(db, token_data.tenant_id)
                
                # Process request
                response = await call_next(request)
                
                return response
                
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Tenant isolation middleware error: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Internal server error"
            )
    
    async def _validate_tenant_and_user(self, db: AsyncSession, token_data: TokenData):
        """
        Validate that:
        1. Tenant exists in database
        2. Tenant is active
        3. User exists in database
        4. User belongs to tenant
        5. User is active
        """
        # Check tenant
        tenant_uuid = uuid_module.UUID(token_data.tenant_id) if isinstance(token_data.tenant_id, str) else token_data.tenant_id
        tenant_result = await db.execute(
            select(Tenant).where(Tenant.id == tenant_uuid)
        )
        tenant = tenant_result.scalar_one_or_none()
        
        if not tenant:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Tenant {token_data.tenant_id} not found"
            )
        
        if tenant.status != TenantStatus.ACTIVE:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Tenant {tenant.slug} is {tenant.status}"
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
        
        if user.tenant_id != tenant_uuid:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User does not belong to this tenant"
            )
        
        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User account is inactive"
            )
        
        logger.info(f"Validated tenant {tenant.slug} and user {user.email}")


# Helper to get credentials from request (for middleware)
from fastapi.security import HTTPBearer

security = HTTPBearer()
