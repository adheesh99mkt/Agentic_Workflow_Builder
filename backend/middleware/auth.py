"""
JWT Authentication and Keycloak integration
Validates tokens and extracts tenant_id, user_id, roles
"""

from fastapi import Depends, HTTPException, status, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
from keycloak import KeycloakOpenID
from config import settings
from typing import Optional
import logging

logger = logging.getLogger(__name__)

# Security scheme
security = HTTPBearer()

# Keycloak client
keycloak_openid = KeycloakOpenID(
    server_url=settings.keycloak_url,
    client_id=settings.keycloak_client_id,
    realm_name=settings.keycloak_realm,
    client_secret_key=settings.keycloak_client_secret
)


class TokenData:
    """Parsed JWT token data"""
    def __init__(
        self,
        sub: str,
        tenant_id: Optional[str],
        roles: list[str],
        email: Optional[str] = None,
        preferred_username: Optional[str] = None
    ):
        self.user_id = sub
        self.tenant_id = tenant_id
        self.roles = roles
        self.email = email
        self.username = preferred_username


async def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)) -> TokenData:
    """
    Verify JWT token from Keycloak
    
    CRITICAL VALIDATIONS:
    1. Token signature (via Keycloak public key)
    2. Token expiration
    3. Required claims: sub, tenant_id, roles
    4. Tenant exists in DB (done in middleware)
    5. User exists in DB (done in middleware)
    
    Returns:
        TokenData with user_id, tenant_id, roles
    
    Raises:
        HTTPException 401 if token is invalid
    """
    token = credentials.credentials
    
    # MOCK AUTH FOR DEVELOPMENT
    if settings.environment == "development" and token == "user-123":
        logger.warning("USING MOCK AUTHENTICATION")
        return TokenData(
            sub="00000000-0000-0000-0000-000000000001",
            tenant_id="00000000-0000-0000-0000-000000000001",
            roles=["tenant_admin", "platform_admin"],
            email="admin@example.com",
            preferred_username="mockuser"
        )
    
    try:
        # Get Keycloak public key
        public_key = (
            "-----BEGIN PUBLIC KEY-----\n"
            + keycloak_openid.public_key()
            + "\n-----END PUBLIC KEY-----"
        )
        
        # Decode and verify token
        payload = jwt.decode(
            token,
            public_key,
            algorithms=["RS256"],
            audience=settings.keycloak_client_id,
            options={
                "verify_signature": True,
                "verify_aud": True,
                "verify_exp": True
            }
        )
        
        # Extract required claims
        user_id: str = payload.get("sub")
        tenant_id: str = payload.get("tenant_id")
        
        # --- FIXED ROLE EXTRACTION ---
        roles: list[str] = []

        # Client roles
        resource_access = payload.get("resource_access", {})
        backend_client_roles = resource_access.get(settings.keycloak_client_id, {})
        roles.extend(backend_client_roles.get("roles", []))

        # Realm roles
        realm_access = payload.get("realm_access", {})
        roles.extend(realm_access.get("roles", []))

        # Remove duplicates
        roles = list(set(roles))
    
        # Validate required claims
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token missing 'sub' claim"
            )
    
        # tenant_id is optional for platform_admin (they can create tenants)
        # but required for all other users
        is_platform_admin = "platform_admin" in roles
        if not tenant_id and not is_platform_admin:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token missing 'tenant_id' claim"
            )
        
        if not roles:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token missing roles"
            )
        
        logger.info(f"Token verified for user {user_id}, tenant {tenant_id}, roles {roles}")
        
        return TokenData(
            sub=user_id,
            tenant_id=tenant_id,
            roles=roles,
            email=payload.get("email"),
            preferred_username=payload.get("preferred_username")
        )
        
    except JWTError as e:
        logger.error(f"JWT validation failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid token: {str(e)}",
            headers={"WWW-Authenticate": "Bearer"}
        )
    except Exception as e:
        logger.error(f"Token verification error: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token verification failed",
            headers={"WWW-Authenticate": "Bearer"}
        )


def require_role(required_role: str):
    """
    Dependency to check if user has required role
    
    Usage:
        @app.get("/admin", dependencies=[Depends(require_role("tenant_admin"))])
    """
    async def role_checker(token_data: TokenData = Depends(verify_token)):
        if required_role not in token_data.roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Role '{required_role}' required"
            )
        return token_data
    
    return role_checker


def require_any_role(required_roles: list[str]):
    """
    Dependency to check if user has any of the required roles
    """
    async def role_checker(token_data: TokenData = Depends(verify_token)):
        if not any(role in token_data.roles for role in required_roles):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"One of roles {required_roles} required"
            )
        return token_data
    
    return role_checker


async def get_current_user(token_data: TokenData = Depends(verify_token)) -> TokenData:
    """
    Dependency to get current authenticated user
    Use this in route handlers
    """
    return token_data
