from keycloak import KeycloakAdmin
from config import settings
import logging

def check_realms():
    try:
        # Try to connect to master to list all realms
        admin = KeycloakAdmin(
            server_url="http://localhost:8080",
            username="admin",
            password="admin123",
            realm_name="master",
            verify=False
        )
        realms = admin.get_realms()
        print("REALMS FOUND:", [r['realm'] for r in realms])
    except Exception as e:
        print(f"FAILED TO LIST REALMS: {e}")

if __name__ == "__main__":
    check_realms()
