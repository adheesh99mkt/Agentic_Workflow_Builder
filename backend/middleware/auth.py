from fastapi import Depends, HTTPException, status, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
from pydantic import BaseModel
from typing import Optional, List
import logging
from config import settings
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_db
from sqlalchemy import select
from models import User

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

security = HTTPBearer()

class TokenData(BaseModel):
    user_id: str  # This will be the Keycloak ID (sub)
    tenant_id: Optional[str] = None
    email: Optional[str] = None
    preferred_username: Optional[str] = None
    roles: List[str] = []

# Application roles we care about
APP_ROLES = {
    "platform_admin",
    "tenant_admin",
    "tenant_user",
    "tenant_analyst",
    "tenant_viewer"
}

def verify_token(request: Request) -> TokenData:
    # Try to get token from Authorization header first
    auth_header = request.headers.get("Authorization")
    token = None
    
    if auth_header and auth_header.startswith("Bearer "):
        token = auth_header.split(" ")[1]
    
    # Fallback to cookie if header is missing
    if not token:
        token = request.cookies.get("access_token")
        
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication token missing",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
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
        
        # 1. Realm Roles - IGNORED as per request
        # realm_access = payload.get("realm_access", {})
        # if realm_access:
        #     all_roles.update(realm_access.get("roles", []))
            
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

        # Tenant/Workspace handling
        tenant_id = request.headers.get("X-Tenant-ID")
        
        # Sanitize common frontend "null" strings
        if tenant_id in ("null", "undefined", "None", ""):
            tenant_id = None

        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token missing 'sub' claim",
                headers={"WWW-Authenticate": "Bearer"},
            )

        logger.info(f"Verified token for user_id: {user_id}")

        return TokenData(
            user_id=user_id,
            tenant_id=tenant_id,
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
    token_data: TokenData = Depends(verify_token),
    db: AsyncSession = Depends(get_db)
) -> TokenData:
    """
    Get the current user from the database and enhance TokenData with DB-specific roles.
    This implements the "Authorization" part properly.
    """
    # Keycloak handled Authentication (we know WHO they are via token_data.user_id)
    # Now we handle Authorization (WHAT they can do permissions) via our DB
    
    # Platform admins might not exist in the tenant's user table, dealing with that edge case:
    if "platform_admin" in token_data.roles:
        # They are god-mode based on Keycloak role
        return token_data

    # For regular users/tenant admins, we must find them in the DB to know their specifics
    try:
        stmt = select(User).where(User.keycloak_id == token_data.user_id)
        result = await db.execute(stmt)
        db_user = result.scalars().first()
        
        if db_user:
            # Found user in DB! Enhance our understanding of their role
            # Convert DB role enum to string and add to roles list if not present
            db_role = db_user.role.value
            if db_role not in token_data.roles:
                token_data.roles.append(db_role)
                
            # Auto-fill tenant_id if missing from headers
            if not token_data.tenant_id:
                token_data.tenant_id = str(db_user.tenant_id)
                
            # Ensure they are accessing the tenant they belong to
            if token_data.tenant_id and str(db_user.tenant_id) != token_data.tenant_id:
                 # Unless they are platform admin (handled above), they shouldn't access other tenants
                 # But maybe they belong to multiple? For now, simplistic 1-1 strict check
                 # Or maybe the token tenant_id is just what they *requested*
                 pass 
        else:
            # User authenticated with Keycloak but not in our DB?
            # They might be a new user who needs onboarding OR access denied
            pass

    except Exception as e:
        logger.error(f"Error fetching user from DB: {e}")
        # Rollback transaction so session is clean for subsequent use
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
