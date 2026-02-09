import asyncio
from services.keycloak_client import keycloak_client
import sys

async def check(email):
    if not keycloak_client.admin:
        print("KC Admin not init")
        return
    
    users = keycloak_client.admin.get_users({"email": email})
    if users:
        u = users[0]
        print(f"KEYCLOAK USER FOUND: {u['email']}")
        print(f"KC_ID: {u['id']}")
        print(f"USERNAME: {u['username']}")
    else:
        print(f"KEYCLOAK USER NOT FOUND: {email}")

if __name__ == "__main__":
    email = sys.argv[1] if len(sys.argv) > 1 else "adheekv99@gmail.com"
    asyncio.run(check(email))
