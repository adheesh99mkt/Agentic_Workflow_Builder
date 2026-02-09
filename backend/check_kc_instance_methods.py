import asyncio
from services.keycloak_client import keycloak_client
from keycloak import KeycloakAdmin

async def debug_admin():
    print(f"Admin Type: {type(keycloak_client.admin)}")
    print(f"Has update_authentication_flow_execution: {hasattr(keycloak_client.admin, 'update_authentication_flow_execution')}")
    
    # Try to find a similar method
    matches = [m for m in dir(keycloak_client.admin) if "flow" in m.lower()]
    print(f"Flow methods: {matches}")

if __name__ == "__main__":
    asyncio.run(debug_admin())
