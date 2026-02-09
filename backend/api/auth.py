from fastapi import APIRouter, Depends, HTTPException, status, Response, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel
import httpx
from jose import jwt
from config import settings
from services.keycloak_client import keycloak_client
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
