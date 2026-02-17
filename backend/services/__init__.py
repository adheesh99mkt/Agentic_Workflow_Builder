"""
Services Package
================

This package contains business logic services that handle application functionality.
Services are organized by functional domain and provide clean separation between
business logic and API endpoints.

Architecture:
- Each service is a class-based component following the Service pattern
- Services are instantiated as singletons for consistent state management
- Clear separation of concerns between domains

Submodules:
- administration: Administrative services (user management, roles, etc.)
- developer: Developer tool services
- home: Dashboard and home-related services
- other: Miscellaneous services
- profile: User profile services
- shared: Common utilities and shared services
- studio: Agent and template services

Usage:
    from services import EmailService, PermissionService
    
    # Services are automatically instantiated
    email_service.send_verification_email("user@example.com")
"""

# Import key service classes for easy access
# Administration Services
from .administration.email_service import EmailService
from .administration.permission_service import PermissionService
from .administration.usage_tracker import UsageTrackerService
from .administration.cost_calculator import CostCalculatorService
from .administration.menu_access_control import MenuAccessControlService
from .administration.custom_role_service import CustomRoleService

# Import EncryptionService from developer module to avoid circular import
from .developer.encryption import EncryptionService

# Developer Services
from .developer import (
    EncryptionService as DeveloperEncryptionService,
    IntrospectionService,
    OpenAIClientService,
    QueryEmbeddingsService,
    SchemaIntelligenceService,
    SchemaValidatorService,
    WebhookDispatcherService
)

# Shared Services
from .shared import (
    CacheManagerService,
    JobQueueService,
    PolicyEngineService,
    ResultCacheService,
    SemanticCacheService
)

# Studio Services
from .studio import (
    BlueprintValidatorService,
    BuilderOrchestratorService,
    MCPGraphBuilderService,
    MCPStorageService,
    MCPMemoryService
)

# Profile Services
from .profile import (
    KeycloakClientService
)

# Export main service classes
__all__ = [
    # === Administration Services ===
    'EmailService',
    'PermissionService',
    'UsageTrackerService',
    'CostCalculatorService',
    'EncryptionService',
    'MenuAccessControlService',
    'CustomRoleService',
    
    # === Developer Services ===
    'DeveloperEncryptionService',
    'IntrospectionService',
    'OpenAIClientService',
    'QueryEmbeddingsService',
    'SchemaIntelligenceService',
    'SchemaValidatorService',
    'WebhookDispatcherService',
    
    # === Shared Services ===
    'CacheManagerService',
    'JobQueueService',
    'PolicyEngineService',
    'ResultCacheService',
    'SemanticCacheService',
    
    # === Studio Services ===
    'BlueprintValidatorService',
    'BuilderOrchestratorService',
    'MCPGraphBuilderService',
    'MCPStorageService',
    'MCPMemoryService',
    
    # === Profile Services ===
    'KeycloakClientService'
]