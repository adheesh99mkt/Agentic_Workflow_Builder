import asyncio
from services.keycloak_client import keycloak_client
from config import settings

async def check_target_realm():
    if not keycloak_client.admin:
        print("Keycloak Admin not initialized")
        return

    try:
        print(f"Target Realm: {settings.keycloak_realm}")
        keycloak_client.admin.realm_name = settings.keycloak_realm
        clients = keycloak_client.admin.get_clients()
        print(f"--- Clients in '{settings.keycloak_realm}' ---")
        for client in clients:
            print(f"- {client.get('clientId')}")
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(check_target_realm())
