from keycloak import KeycloakAdmin
from config import settings
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("kc_diag")

def test_connection(auth_realm):
    print(f"\n--- Testing Admin Auth in Realm: {auth_realm} ---")
    try:
        admin = KeycloakAdmin(
            server_url=settings.keycloak_url,
            username=settings.keycloak_admin_user,
            password=settings.keycloak_admin_password,
            realm_name=auth_realm,
            user_realm_name=settings.keycloak_realm,
            verify=False
        )
        # Try a simple operation
        count = admin.users_count()
        print(f"✅ SUCCESS! Authenticated via '{auth_realm}'. Found {count} users in '{settings.keycloak_realm}'.")
        return True
    except Exception as e:
        print(f"❌ FAILED in '{auth_realm}': {e}")
        return False

if __name__ == "__main__":
    print(f"Settings: URL={settings.keycloak_url}, User={settings.keycloak_admin_user}, Target={settings.keycloak_realm}")
    
    # Try current setting
    test_connection(settings.keycloak_realm)
    
    # Try master fallback
    test_connection("master")
