import asyncio
from services.keycloak_client import keycloak_client
from config import settings

async def list_clients():
    if not keycloak_client.admin:
        print("Keycloak Admin not initialized")
        return

    try:
        clients = keycloak_client.admin.get_clients()
        client_ids = [c.get('clientId') for c in clients]
        print(f"--- Client Check in Realm '{settings.keycloak_realm}' ---")
        
        targets = ["frontend-client", "backend-client"]
        for target in targets:
            if target in client_ids:
                print(f"✅ FOUND: {target}")
            else:
                print(f"❌ NOT FOUND: {target}")
        
        print("\nAll Available Client IDs:")
        for cid in client_ids:
            print(f"- {cid}")
            
    except Exception as e:
        print(f"Error listing clients: {e}")

if __name__ == "__main__":
    asyncio.run(list_clients())
