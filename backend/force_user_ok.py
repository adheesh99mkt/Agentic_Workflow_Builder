import asyncio
from services.keycloak_client import keycloak_client
import sys

async def reset_pw(user_id, password):
    if not keycloak_client.admin:
        print("KC Admin not init")
        return
    
    try:
        # Re-set password just to be sure
        keycloak_client.admin.set_user_password(user_id=user_id, password=password, temporary=False)
        print("✅ Password reset successfully")
        
        # Also check if user is enabled
        keycloak_client.admin.update_user(user_id=user_id, payload={"enabled": True, "emailVerified": True})
        print("✅ User forced to Enabled and Verified")
    except Exception as e:
        print(f"FAILED: {e}")

if __name__ == "__main__":
    uid = sys.argv[1] if len(sys.argv) > 1 else "24fa780a-f833-4a58-8825-786f5853fab7"
    pw = sys.argv[2] if len(sys.argv) > 2 else "password123456"
    asyncio.run(reset_pw(uid, pw))
