import asyncio
from services.keycloak_client import keycloak_client

async def list_usernames():
    if not keycloak_client.admin: return
    users = keycloak_client.admin.get_users()
    print(f"DEBUG: Found {len(users)} users in Realm {keycloak_client.admin.realm_name}")
    for u in users:
        print(f" - '{u['username']}' (ID: {u['id']})")

if __name__ == "__main__":
    asyncio.run(list_usernames())
