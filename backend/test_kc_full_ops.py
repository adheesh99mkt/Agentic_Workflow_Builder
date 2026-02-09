from config import settings
from keycloak import KeycloakAdmin

def test_full():
    try:
        print(f"Connecting to {settings.keycloak_url} as {settings.keycloak_admin_user}...")
        admin = KeycloakAdmin(
            server_url=settings.keycloak_url,
            username=settings.keycloak_admin_user,
            password=settings.keycloak_admin_password,
            realm_name="master",
            verify=False
        )
        
        # Manually switch realm for operations
        admin.realm_name = settings.keycloak_realm
        
        # Test 1: Get user count in ai-platform
        count = admin.users_count()
        print(f"Test 1: Found {count} users in {settings.keycloak_realm}")
        
        # Test 2: Try to find a non-existent user
        users = admin.get_users({"email": "nonexistent_diag_test@example.com"})
        print(f"Test 2: Search worked, found {len(users)} users.")
        
        print("✅ FULL DIAGONSTIC SUCCESS!")
    except Exception as e:
        print(f"❌ FAILED: {e}")

if __name__ == "__main__":
    test_full()
