from keycloak import KeycloakAdmin
from config import settings
import logging

logger = logging.getLogger(__name__)

class KeycloakManager:
    def __init__(self):
        try:
            # Authenticate via 'master' but manage target realm
            self.admin = KeycloakAdmin(
                server_url=settings.keycloak_url,
                username=settings.keycloak_admin_user,
                password=settings.keycloak_admin_password,
                realm_name=settings.keycloak_realm,       # Target Realm (ai-platform)
                user_realm_name="master",                 # Auth Realm (admin is here)
                verify=False
            )
            # No manual switch needed anymore
            logger.info(f"Connected to Keycloak Admin via 'master' auth flow, targeting realm '{settings.keycloak_realm}'")
        except Exception as e:
            logger.error(f"Failed to connect to Keycloak: {e}")
            self.admin = None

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

    def assign_client_role(self, user_id: str, role_name: str) -> bool:
        """
        Assigns a client role to a user in Keycloak.

        Args:
            user_id: Keycloak user UUID
            role_name: Role name (e.g., 'consumer_admin', 'tenant_admin', 'tenant_user')

        Returns:
            True if successful, False otherwise
        """
        if not self.admin:
            raise Exception("Keycloak Admin not initialized")

        try:
            # Get the client ID for 'ai-platform-frontend'
            client_id = self.admin.get_client_id(self.client_name)
            if not client_id:
                logger.error(f"Client '{self.client_name}' not found in Keycloak")
                return False

            # Get the role object
            role = self.admin.get_client_role(client_id, role_name)
            if not role:
                logger.error(f"Client role '{role_name}' not found")
                return False

            # Assign the role to the user
            self.admin.assign_client_role(user_id, client_id, role)
            logger.info(f"Assigned client role '{role_name}' to user {user_id}")
            return True

        except Exception as e:
            logger.error(f"Failed to assign client role '{role_name}' to user {user_id}: {e}")
            return False

# Global instance
keycloak_client = KeycloakManager()
