"""
Inspect Keycloak Client Configuration
To debug 401 Errors during Token Exchange
"""
import asyncio
import logging
import json
from services.keycloak_client import keycloak_client
from config import settings

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def inspect_client():
    print("="*60)
    print(f"🕵️ INSPECTING CLIENT: {settings.keycloak_frontend_client_id}")
    print(f"   Realm: {settings.keycloak_realm}")
    print("="*60)

    try:
        # Get Admin Connection
        if not keycloak_client.admin:
            print("❌ Admin client not initialized")
            return

        conn = keycloak_client.admin.connection
        
        # 1. Search for client by clientId
        clients_url = f"{settings.keycloak_url}/admin/realms/{settings.keycloak_realm}/clients"
        response = conn.raw_get(clients_url, params={"clientId": settings.keycloak_frontend_client_id})
        
        if response.status_code != 200:
            print(f"❌ Failed to fetch clients: {response.status_code} {response.text}")
            return
            
        clients = response.json()
        if not clients:
            print(f"❌ Client '{settings.keycloak_frontend_client_id}' NOT FOUND in realm '{settings.keycloak_realm}'")
            return
            
        client = clients[0]
        
        # 2. Print Details
        print(f"✅ Client Found: ID={client['id']}")
        
        public_client = client.get('publicClient', False)
        print(f"   • Public Client: {public_client}  <-- CRITICAL")
        if not public_client:
            print("     ⚠️ WARNING: Client is Confidential (Requires Client Secret).")
            print("     Backend auth.py DOES NOT send secret for PKCE flow.")
            print("     ACTION: Enable 'Public Client' / Disable 'Client Authentication' in Keycloak.")

        redirect_uris = client.get('redirectUris', [])
        print(f"   • Redirect URIs: {redirect_uris}")
        
        web_origins = client.get('webOrigins', [])
        print(f"   • Web Origins: {web_origins}")
        
        # 3. Check Protocol Mappers (optional)
        
        print("\nAnalyze against your Frontend URL:")
        print("   If you are on http://localhost:3000, ensure http://localhost:3000/* is in Redirect URIs.")
        print("   If you are on http://localhost:5173, ensure http://localhost:5173/* is in Redirect URIs.")

    except Exception as e:
        print(f"❌ Exception: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    inspect_client()
