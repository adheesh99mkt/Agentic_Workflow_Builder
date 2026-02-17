import asyncio
from services.keycloak_client import keycloak_client
import sys

async def check_user(user_id):
    if not keycloak_client.admin:
        print("KC Admin not init")
        return
    
    try:
        user = keycloak_client.admin.get_user(user_id)
        print(f"USER: {user.get('email')}")
        print(f"Enabled: {user.get('enabled')}")
        print(f"Email Verified: {user.get('emailVerified')}")
        print(f"Required Actions: {user.get('requiredActions')}")
    except Exception as e:
        print(f"ERROR: {e}")

if __name__ == "__main__":
    uid = sys.argv[1] if len(sys.argv) > 1 else "24fa780a-f833-4a58-8825-786f5853fab7"
    asyncio.run(check_user(uid))
