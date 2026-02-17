"""
Middleware Package

This package contains FastAPI middleware components that handle cross-cutting concerns
across the application. Middleware provides authentication, authorization, and
context management for all API requests.

Key Components:
- auth.py: Authentication middleware for JWT token validation and user context
- permissions.py: Role-based access control and permission checking
- policy_enforcer.py: Business policy enforcement and compliance checking
- workspaces.py: Multi-tenancy context management and workspace isolation
- error_handler.py: Centralized error handling and response formatting

Architecture Principles:
- Middleware follows the FastAPI ASGI middleware specification
- Applied in a specific order to ensure proper request/response flow
- Each middleware focuses on a single responsibility (separation of concerns)
- State is passed through the request context for downstream access

Usage Example:
    from backend.middleware import auth_middleware, permissions_middleware
    
    app.add_middleware(auth_middleware)
    app.add_middleware(permissions_middleware)
    app.add_middleware(workspace_middleware)

The middleware chain typically processes requests in this order:
1. Error Handler - Catches and formats exceptions
2. Authentication - Validates JWT tokens and establishes user context
3. Workspace Context - Sets tenant/workspace context for multi-tenancy
4. Permissions - Enforces role-based access control
5. Policy Enforcement - Applies business rules and compliance checks
"""

# Import core middleware components for easy access
from backend.middleware.auth import (
    get_current_user, 
    require_role, 
    require_any_role, 
    require_permission,
    require_any_permission,
    TokenData,
    get_user_menu_items,
    build_nested_menu_tree
)
from backend.middleware.permissions import permission_middleware
from backend.middleware.workspaces import workspaceIsolationMiddleware
from backend.middleware.policy_enforcer import PolicyEnforcerMiddleware

# Create middleware instances for registration
# Note: Auth middleware is typically handled via dependencies, not global middleware
permissions_middleware = permission_middleware
workspace_middleware = workspaceIsolationMiddleware()

# Export all middleware components
__all__ = [
    'get_current_user',
    'require_role',
    'require_any_role',
    'require_permission',
    'require_any_permission',
    'TokenData',
    'get_user_menu_items',
    'build_nested_menu_tree',
    'permission_middleware',
    'workspaceIsolationMiddleware',
    'PolicyEnforcerMiddleware',
    'permissions_middleware',
    'workspace_middleware'
]