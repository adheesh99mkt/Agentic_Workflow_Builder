"""
Profile Services
================

Services for authentication and authorization including user management,
token issuance, and access control.

Service Classes:
- KeycloakManagerService: Manage Keycloak authentication and user operations

Architecture:
- Services follow the class-based Service pattern
- Integration with Keycloak identity management
- Handles authentication, authorization, and user profile management

Usage:
    from services.profile import KeycloakManagerService, keycloak_client
    
    # Service instance and client are automatically available
    user = await keycloak_manager_service.get_user(user_id)
    token = await keycloak_client.get_token(username, password)
"""

# Import profile service classes
from backend.services.profile.keycloak_client import KeycloakClientService, keycloak_client_service


# Export profile services
__all__ = [
    # === Profile Services ===
    'KeycloakClientService',
    'keycloak_client_service'
]