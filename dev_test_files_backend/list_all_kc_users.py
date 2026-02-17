import asyncio
from services.keycloak_client import keycloak_client

async def list_users():
    if not keycloak_client.admin: return
    users = keycloak_client.admin.get_users()
    for u in users:
        print(f"USERNAME: {u.get('username')} | EMAIL: {u.get('email')} | ID: {u.get('id')}")

if __name__ == "__main__":
    asyncio.run(list_users())
