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
        self.client_name = "backend-client"
        self.admin = None
        self._connect()

    def _connect(self):
        """Authenticate via master realm, manage target realm.

        user_realm_name="master"  → get token from /realms/master/protocol/openid-connect/token
        realm_name=keycloak_realm → all user/role API calls hit /admin/realms/ai-platform/...
        This is the correct python-keycloak 3.x pattern; the old approach of setting
        realm_name="master" then reassigning admin.realm_name caused users to land
        in the master realm instead of the target realm.
        """
        try:
            self.admin = KeycloakAdmin(
                server_url=settings.keycloak_url,
                username=settings.keycloak_admin_user,
                password=settings.keycloak_admin_password,
                realm_name=settings.keycloak_realm,   # realm to manage (ai-platform)
                user_realm_name="master",              # realm where the admin user lives
                verify=False
            )
            logger.info(f"Connected to Keycloak Admin (user_realm=master, managing '{settings.keycloak_realm}')")
        except Exception as e:
            logger.error(f"Failed to connect to Keycloak: {e}")
            self.admin = None

    def _call(self, fn):
        """Execute fn(); on invalid_grant (stale token after Keycloak restart), reconnect and retry once."""
        try:
            return fn()
        except Exception as e:
            if "invalid_grant" in str(e) or "Invalid refresh token" in str(e):
                logger.info("Keycloak token expired — reconnecting and retrying...")
                self._connect()
                if not self.admin:
                    raise Exception("Failed to reconnect to Keycloak Admin")
                return fn()
            raise

    def user_exists(self, email: str) -> bool:
        """Return True if a user with the given email already exists in Keycloak."""
        if not self.admin:
            raise Exception("Keycloak Admin not initialized")
        users = self._call(lambda: self.admin.get_users({"email": email}))
        return bool(users)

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
            users = self._call(lambda: self.admin.get_users({"email": email}))
            if users:
                logger.info(f"User {email} already exists in Keycloak: {users[0]['id']}")
                return users[0]['id']

            user_payload = {
                "email": email,
                "username": email,
                "firstName": first_name,
                "lastName": last_name,
                "enabled": True,
                "emailVerified": False,
            }

            new_user_id = self._call(lambda: self.admin.create_user(user_payload))

            if password:
                self._call(lambda: self.admin.set_user_password(user_id=new_user_id, password=password, temporary=False))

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
            if not client_id:
                client_id = self._call(lambda: self.admin.get_client_id(settings.keycloak_backend_client_id))
                if not client_id:
                    logger.error(f"Client '{settings.keycloak_backend_client_id}' not found in Keycloak realm '{settings.keycloak_realm}'")
                    return False

            role = self._call(lambda: self.admin.get_client_role(client_id, role_name))
            if not role:
                logger.error(f"Client role '{role_name}' not found in client '{settings.keycloak_backend_client_id}'")
                return False

            self._call(lambda: self.admin.assign_client_role(user_id, client_id, [role]))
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
            role = self._call(lambda: self.admin.get_realm_role(role_name))
            if not role:
                logger.error(f"Realm role '{role_name}' not found")
                return False

            self._call(lambda: self.admin.assign_realm_roles(user_id, [role]))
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
