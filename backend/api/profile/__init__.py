"""
Profile API Routers

This module provides FastAPI routers for user profile management and authentication.
The profile module handles user identity, authentication flows, and profile
management operations with secure integration to external identity providers.

Core Modules:
- auth: Authentication endpoints including login, logout, token management, and user registration

System Architecture:
- Profile APIs handle user authentication and profile management operations
- Integration with Keycloak for enterprise-grade identity and access management
- JWT token handling for secure session management and API authentication
- User profile CRUD operations with validation and security controls
- Support for multi-factor authentication and secure credential management

Usage Example:
    from backend.api.profile import router as profile_router
    app.include_router(profile_router, prefix="/api/v1/profile", tags=["profile"])

The profile module enables:
- Secure user authentication with industry-standard protocols
- Comprehensive profile management and user data operations
- Integration with external identity providers for single sign-on
- Token-based authentication for API security
- User lifecycle management from registration to deactivation
"""

from fastapi import APIRouter

# Import individual routers
from backend.api.profile.auth import auth_router

# Create main profile router
profile_router = APIRouter(prefix="/profile", tags=["profile"])

# Include all sub-routers
profile_router.include_router(auth_router)

__all__ = ['profile_router']
