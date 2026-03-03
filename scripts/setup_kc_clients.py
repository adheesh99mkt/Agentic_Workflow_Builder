import asyncio
from services.keycloak_client import keycloak_client
from config import settings

async def setup_missing_clients():
    if not keycloak_client.admin:
        print("Keycloak Admin not initialized")
        return

    try:
        keycloak_client.admin.realm_name = settings.keycloak_realm
        clients = keycloak_client.admin.get_clients()
        client_ids = [c.get('clientId') for c in clients]
        
        # 1. Create frontend-client (Public)
        if "frontend-client" not in client_ids:
            print("Creating frontend-client...")
            keycloak_client.admin.create_client({
                "clientId": "frontend-client",
                "publicClient": True,
                "directAccessGrantsEnabled": True,
                "standardFlowEnabled": True,
                "rootUrl": "http://localhost:3001",
                "baseUrl": "http://localhost:3001",
                "redirectUris": ["http://localhost:3000/*", "http://localhost:3001/*", "http://localhost:5173/*"],
                "webOrigins": ["*"],
                "protocol": "openid-connect",
                "attributes": {
                    "pkce.code.challenge.method": "S256"
                }
            })
            print("✅ Created frontend-client")
        else:
            print("⚠️ frontend-client already exists")

        # 2. Create backend-client (Confidential)
        if "backend-client" not in client_ids:
            print("Creating backend-client...")
            keycloak_client.admin.create_client({
                "clientId": "backend-client",
                "publicClient": False,
                "secret": "se2j641SeUdDLDOW4r5wFSSBy6bljrXI", # Matching your .env
                "serviceAccountsEnabled": True,
                "directAccessGrantsEnabled": True,
                "standardFlowEnabled": True,
                "redirectUris": ["http://localhost:8000/*"],
                "protocol": "openid-connect"
            })
            print("✅ Created backend-client")
        else:
            print("⚠️ backend-client already exists")

    except Exception as e:
        print(f"Error setting up clients: {e}")

if __name__ == "__main__":
    asyncio.run(setup_missing_clients())
