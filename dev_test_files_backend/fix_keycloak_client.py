"""
Fix Keycloak Client Configuration
Adds missing Redirect URIs and Web Origins for frontend-client
"""
import sys
import logging
import json
from services.keycloak_client import keycloak_client
from config import settings

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def fix_client():
    print("="*60)
    print(f"🔧 FIXING CLIENT: {settings.keycloak_frontend_client_id}")
    print(f"   Realm: {settings.keycloak_realm}")
    print("="*60)

    try:
        if not keycloak_client.admin:
            print("❌ Admin client not initialized")
            return

        conn = keycloak_client.admin.connection
        
        # 1. Find Client
        clients_url = f"{settings.keycloak_url}/admin/realms/{settings.keycloak_realm}/clients"
        response = conn.raw_get(clients_url, params={"clientId": settings.keycloak_frontend_client_id})
        
        if response.status_code != 200 or not response.json():
            print(f"❌ Client not found: {response.text}")
            return
            
        client = response.json()[0]
        client_id_uuid = client['id']
        current_redirects = client.get('redirectUris', [])
        current_origins = client.get('webOrigins', [])
        
        print(f"✅ Found Client UUID: {client_id_uuid}")
        print(f"   Current Redirects: {current_redirects}")
        
        # 2. Update Configuration
        new_redirects = set(current_redirects)
        # Add common local dev ports
        new_redirects.add("http://localhost:3000/*")
        new_redirects.add("http://localhost:5173/*")
        new_redirects.add("http://127.0.0.1:3000/*")
        new_redirects.add("http://127.0.0.1:5173/*")
        
        new_origins = set(current_origins)
        new_origins.add("+") # Allow all redirect URIs to be origins
        
        payload = {
            "redirectUris": list(new_redirects),
            "webOrigins": list(new_origins),
            "publicClient": True, # Ensure it stays Public
            "standardFlowEnabled": True,
            "directAccessGrantsEnabled": True
        }
        
        print(f"🚀 Updating with: {json.dumps(payload, indent=2)}")
        
        update_url = f"{settings.keycloak_url}/admin/realms/{settings.keycloak_realm}/clients/{client_id_uuid}"
        update_response = conn.raw_put(update_url, data=json.dumps(payload))
        
        if update_response.status_code == 204:
            print("✅ SUCCESS! Client updated.")
            print("   Please retry login in the frontend.")
        else:
            print(f"❌ Failed to update: {update_response.status_code} {update_response.text}")

    except Exception as e:
        print(f"❌ Exception: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    fix_client()
