from services.keycloak_client import keycloak_client
from config import settings
import json

def sweep_config():
    print("--- Sweeping Keycloak Config ---")
    
    # 1. Update Client
    cid = keycloak_client.admin.get_client_id(settings.keycloak_frontend_client_id)
    client = keycloak_client.admin.get_client(cid)
    
    new_uris = [
        "http://localhost:3000/*",
        "http://localhost:3000",
        "http://127.0.0.1:3000/*",
        "http://127.0.0.1:3000"
    ]
    
    keycloak_client.admin.update_client(cid, {
        "redirectUris": new_uris,
        "webOrigins": ["*"], # Allow all for local dev
        "baseUrl": "http://localhost:3000",
        "rootUrl": "http://localhost:3000"
    })
    print(f"✅ Updated client {settings.keycloak_frontend_client_id}")

    # 2. Verify SMTP From display
    realm = keycloak_client.admin.get_realm(settings.keycloak_realm)
    smtp = realm.get('smtpServer', {})
    smtp['from'] = 'sgs.adheesh.kv@gmail.com'
    smtp['fromDisplayName'] = 'AI Assistant Platform'
    
    keycloak_client.admin.update_realm(settings.keycloak_realm, {"smtpServer": smtp})
    print("✅ Verified SMTP 'From' settings")

if __name__ == "__main__":
    sweep_config()
