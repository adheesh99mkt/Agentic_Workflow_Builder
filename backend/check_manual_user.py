import asyncio
from services.keycloak_client import keycloak_client

async def check():
    users = keycloak_client.admin.get_users({"email": "test_manual_3@example.com"})
    if users:
        u = users[0]
        print(f"USER: {u['username']}")
        print(f"REQUIRED ACTIONS: {u.get('requiredActions')}")
        print(f"EMAIL VERIFIED: {u.get('emailVerified')}")
        print(f"ENABLED: {u.get('enabled')}")

if __name__ == "__main__":
    asyncio.run(check())
