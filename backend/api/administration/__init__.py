"""
Administration API Routers

This module provides FastAPI routers for administrative functionality including
user management, workspace management, role management, and system administration.
The administration module serves as the central hub for platform governance
and user lifecycle management.

Core Modules:
- consumers: Consumer/tenant management endpoints for multi-tenancy
- invitations: User invitation system and onboarding workflow management
- onboarding: User registration and account creation endpoints
- platform_admin: Platform-level administrative functions and system management
- roles: Role management, permissions, and access control configuration
- users: User management endpoints including CRUD operations and status management
- workspaces: Workspace/tenant management and resource allocation

System Architecture:
- Administration APIs provide comprehensive user and resource management
- Integration with Keycloak for identity and access management
- Role-based access control for secure administrative operations
- Multi-tenancy support through workspace and consumer management
- Audit trail and logging for administrative actions

Usage Example:
    from backend.api.administration import router as admin_router
    app.include_router(admin_router, prefix="/api/v1/administration", tags=["administration"])

The administration module enables:
- Centralized user and resource management
- Secure access control and permission management
- Multi-tenant workspace administration
- System monitoring and platform governance
- Automated user onboarding and invitation workflows
"""

from fastapi import APIRouter

# Import individual routers
from .users import users_router
from .workspaces import workspaces_router
from .roles import roles_router
from .consumers import consumers_router
from .invitations import invitations_router
from .platform_admin import platform_admin_router
from .onboarding import onboarding_router

# Create main administration router
administration_router = APIRouter(prefix="/administration", tags=["administration"])

# Include all sub-routers
administration_router.include_router(users_router)
administration_router.include_router(workspaces_router)
administration_router.include_router(roles_router)
administration_router.include_router(consumers_router)
administration_router.include_router(invitations_router)
administration_router.include_router(platform_admin_router)
administration_router.include_router(onboarding_router)

__all__ = ['administration_router']
