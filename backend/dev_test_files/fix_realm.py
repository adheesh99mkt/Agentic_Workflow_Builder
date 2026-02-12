from services.keycloak_client import keycloak_client
from config import settings

def fix_realm():
    print("--- Fixing Realm Frontend URL ---")
    
    # Set Frontend URL for the realm
    # This is crucial for link generation in emails
    keycloak_client.admin.update_realm(settings.keycloak_realm, {
        "attributes": {
            "frontendUrl": "http://localhost:8080" # Keycloak's own external URL
        },
        "emailTheme": "keycloak"
    })
    print("✅ Set Realm Frontend URL")

if __name__ == "__main__":
    fix_realm()
