import asyncio
from services.keycloak_client import keycloak_client
from config import settings

async def check_client():
    if not keycloak_client.admin: return
    
    clients = keycloak_client.admin.get_clients()
    for c in clients:
        if c.get('clientId') == 'frontend-client':
            print(f"CLIENT: {c.get('clientId')}")
            print(f"Direct Access Grants: {c.get('directAccessGrantsEnabled')}")
            print(f"Public Client: {c.get('publicClient')}")
            print(f"Enabled: {c.get('enabled')}")

if __name__ == "__main__":
    asyncio.run(check_client())
