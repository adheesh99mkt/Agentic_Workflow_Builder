from services.keycloak_client import keycloak_client
from config import settings
import json

def check_realm_config():
    realm = keycloak_client.admin.get_realm(settings.keycloak_realm)
    print("--- Realm Config ---")
    print(f"Frontend URL: {realm.get('attributes', {}).get('frontendUrl')}")
    print(f"Smtp Server: {realm.get('smtpServer')}")
    print(f"Login Theme: {realm.get('loginTheme')}")
    print(f"Email Theme: {realm.get('emailTheme')}")

    # Check client one more time
    cid = keycloak_client.admin.get_client_id(settings.keycloak_frontend_client_id)
    client = keycloak_client.admin.get_client(cid)
    print("\n--- Client Config ---")
    print(f"Client ID: {client.get('clientId')}")
    print(f"Root URL: {client.get('rootUrl')}")
    print(f"Base URL: {client.get('baseUrl')}")
    print(f"Redirect URIs: {client.get('redirectUris')}")

if __name__ == "__main__":
    check_realm_config()
