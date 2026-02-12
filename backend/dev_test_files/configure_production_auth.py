import asyncio
from services.keycloak_client import keycloak_client
from config import settings

async def configure_frontend_client():
    if not keycloak_client.admin:
        print("Keycloak Admin not initialized")
        return

    try:
        # Switch to target realm
        keycloak_client.admin.realm_name = settings.keycloak_realm
        
        # Find frontend-client
        clients = keycloak_client.admin.get_clients()
        client = next((c for c in clients if c['clientId'] == 'frontend-client'), None)
        
        if not client:
            print("frontend-client NOT FOUND. Creating it...")
            # Create if missing
            keycloak_client.admin.create_client({
                "clientId": "frontend-client",
                "publicClient": True,
                "standardFlowEnabled": True,
                "directAccessGrantsEnabled": False, # Disable for production security
                "rootUrl": "http://localhost:3000",
                "baseUrl": "http://localhost:3000",
                "redirectUris": ["http://localhost:3000/*", "http://localhost:5173/*"],
                "webOrigins": ["http://localhost:3000", "http://localhost:5173", "*"],
                "protocol": "openid-connect",
                "attributes": {
                    "pkce.code.challenge.method": "S256"
                }
            })
            print("✅ Created frontend-client with Production settings")
        else:
            print(f"Updating frontend-client (ID: {client['id']})...")
            # Update existing
            keycloak_client.admin.update_client(client['id'], {
                "standardFlowEnabled": True,
                "directAccessGrantsEnabled": False, # Switch off Direct Access
                "redirectUris": ["http://localhost:3000/*", "http://localhost:5173/*"],
                "webOrigins": ["http://localhost:3000", "http://localhost:5173", "*"],
                "attributes": {
                    "pkce.code.challenge.method": "S256"
                }
            })
            print("✅ Updated frontend-client for Authorization Code Flow + PKCE")

    except Exception as e:
        print(f"Error configuring client: {e}")

if __name__ == "__main__":
    asyncio.run(configure_frontend_client())
