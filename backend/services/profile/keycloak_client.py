from keycloak import KeycloakAdmin
from backend.config import settings
import logging

logger = logging.getLogger(__name__)

class KeycloakClientService:
    """Service for managing Keycloak authentication and user operations.
    
    This service provides a wrapper around KeycloakAdmin client for:
    - User management (create, update, delete)
    - Role assignment and management
    - Authentication and token operations
    - Realm and client management
    
    The service uses master realm authentication to manage the target realm.
    All operations are performed through the Keycloak Admin REST API.
    """
    def __init__(self):
        try:
            # In python-keycloak 3.x, realm_name is used for the token URL.
            # Authenticate against 'master' first, then switch to the target realm.
            self.admin = KeycloakAdmin(
                server_url=settings.keycloak_url,
                username=settings.keycloak_admin_user,
                password=settings.keycloak_admin_password,
                realm_name="master",
                verify=False
            )
            # Switch to target realm for all subsequent operations
            self.admin.realm_name = settings.keycloak_realm
            # Client name for client roles
            self.client_name = "backend-client"
            logger.info(f"Connected to Keycloak Admin via 'master' auth flow, targeting realm '{settings.keycloak_realm}'")
        except Exception as e:
            logger.error(f"Failed to connect to Keycloak: {e}")
            self.admin = None
            self.client_name = None

    def create_user(self, email: str, first_name: str = "", last_name: str = "", password: str = None, username: str = None) -> str:
        """
        Creates a new user in Keycloak and returns the ID (UUID).
        If password is provided (Signup flow), sets it and sends Verification Email.
        If no password (Invite flow), sends Update Password + Verify Email.
        """
        if not self.admin:
            raise Exception("Keycloak Admin not initialized")

        try:
            # Check if user exists
            users = self.admin.get_users({"email": email})
            if users:
                logger.info(f"User {email} already exists in Keycloak: {users[0]['id']}")
                return users[0]['id']

            user_payload = {
                "email": email,
                "username": email, # Always use email as username for consistency
                "firstName": first_name,
                "lastName": last_name,
                "enabled": True,
                "emailVerified": False, # SMTP is configured, so we want real verification
            }
            
            # Create User
            new_user_id = self.admin.create_user(user_payload)
            
            if password:
                self.admin.set_user_password(user_id=new_user_id, password=password, temporary=False)

            logger.info(f"Created/Found Keycloak user: {new_user_id}")
            return new_user_id

        except Exception as e:
            logger.error(f"Keycloak Create Error: {e}")
            raise e

    def assign_client_role(self, user_id: str, role_name: str, client_id: str = None) -> bool:
        """
        Assigns a client role to a user in Keycloak for the ai-platform realm.

        Args:
            user_id: Keycloak user UUID
            role_name: Role name (must be one of: 'consumer_admin', 'workspace_admin', 'workspace_user')
            client_id: Optional client ID. If not provided, uses backend-client from settings

        Returns:
            True if successful, False otherwise
        
        Raises:
            Exception: If Keycloak admin is not initialized
        
        Note:
            This method assigns roles at the CLIENT level for the backend-client
            in the ai-platform realm, not at the realm level.
        """
        if not self.admin:
            raise Exception("Keycloak Admin not initialized")

        # Validate role name
        valid_roles = ['consumer_admin', 'workspace_admin', 'workspace_user']
        if role_name not in valid_roles:
            logger.error(f"Invalid role name '{role_name}'. Must be one of: {valid_roles}")
            return False

        try:
            # Use provided client_id or get backend-client ID
            if not client_id:
                client_id = self.admin.get_client_id(settings.keycloak_backend_client_id)
                if not client_id:
                    logger.error(f"Client '{settings.keycloak_backend_client_id}' not found in Keycloak realm '{settings.keycloak_realm}'")
                    return False

            # Get the role object from the specific client
            role = self.admin.get_client_role(client_id, role_name)
            if not role:
                logger.error(f"Client role '{role_name}' not found in client '{settings.keycloak_backend_client_id}'")
                return False

            # Assign the role to the user at client level
            self.admin.assign_client_role(user_id, client_id, [role])
            logger.info(f"✅ Assigned client role '{role_name}' from '{settings.keycloak_backend_client_id}' to user {user_id} in realm '{settings.keycloak_realm}'")
            return True

        except Exception as e:
            logger.error(f"❌ Failed to assign client role '{role_name}' to user {user_id}: {e}")
            return False

    def assign_realm_role(self, user_id: str, role_name: str) -> bool:
        """
        Assigns a realm role to a user in Keycloak.

        Args:
            user_id: Keycloak user UUID
            role_name: Realm role name (e.g., 'platform_admin')

        Returns:
            True if successful, False otherwise
        """
        if not self.admin:
            raise Exception("Keycloak Admin not initialized")

        try:
            # Get the realm role object
            role = self.admin.get_realm_role(role_name)
            if not role:
                logger.error(f"Realm role '{role_name}' not found")
                return False

            # Assign the realm role to the user
            self.admin.assign_realm_roles(user_id, [role])
            logger.info(f"Assigned realm role '{role_name}' to user {user_id}")
            return True

        except Exception as e:
            logger.error(f"Failed to assign realm role '{role_name}' to user {user_id}: {e}")
            return False

    def assign_role_by_type(self, user_id: str, role_name: str, is_realm_role: bool = False) -> bool:
        """
        Assigns either a realm role or client role based on the role type.

        Args:
            user_id: Keycloak user UUID
            role_name: Role name
            is_realm_role: True for realm roles, False for client roles

        Returns:
            True if successful, False otherwise
        """
        if is_realm_role:
            return self.assign_realm_role(user_id, role_name)
        else:
            return self.assign_client_role(user_id, role_name)

# Global instance
keycloak_client_service = KeycloakClientService()
