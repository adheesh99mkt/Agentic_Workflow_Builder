"""
Administration Services
======================

Services for administrative functionality including user management,
workspace management, roles, permissions, and system configuration.

Service Classes:
- EmailService: Handle email sending and verification via Keycloak
- PermissionService: Centralized RBAC with optional Redis cache
- UsageTrackerService: Track system usage and resource consumption
- CostCalculatorService: Calculate usage costs and billing
- EncryptionService: Handle database credential encryption
- MenuAccessControlService: Handle menu item access control
- CustomRoleService: Manage custom user roles
- FeatureFlagsService: Manage feature toggle system

Architecture:
- All services follow the class-based Service pattern
- Services are instantiated as singletons
- Clear separation between authentication and authorization logic

Usage:
    from services.administration import EmailService, PermissionService
    
    # Services are automatically available as instances
    email_service.send_verification_email("user@example.com")
    permission_service.check_permission(user_id, "read", resource_id)
"""

# Import main service classes
# Core Administration Services
from .permission_service import PermissionService
from .email_service import EmailService
from .usage_tracker import UsageTrackerService
from .cost_calculator import CostCalculatorService
from .menu_access_control import MenuAccessControlService
from .custom_role_service import CustomRoleService
from .feature_flags import FeatureFlagsService

# Note: MenuService is not yet implemented due to circular import issues

# Export all services
__all__ = [
    # === Core Administration Services ===
    'PermissionService',
    'EmailService',
    'UsageTrackerService',
    'CostCalculatorService',
    'MenuAccessControlService',
    'CustomRoleService',
    'FeatureFlagsService',
    
    # === Note ===
    # 'MenuService' is not yet implemented due to circular import issues
]