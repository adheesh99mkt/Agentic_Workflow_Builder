from config import settings
from keycloak import KeycloakAdmin

def test():
    try:
        print(f"Connecting to {settings.keycloak_url} as {settings.keycloak_admin_user}")
        admin = KeycloakAdmin(
            server_url=settings.keycloak_url,
            username=settings.keycloak_admin_user,
            password=settings.keycloak_admin_password,
            realm_name="master",
            verify=False
        )
        realms = admin.get_realms()
        print("SUCCESS! Realms:", [r['realm'] for r in realms])
    except Exception as e:
        print(f"FAILED: {e}")

if __name__ == "__main__":
    test()
