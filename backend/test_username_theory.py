import asyncio
from services.keycloak_client import keycloak_client
from keycloak import KeycloakOpenID
from config import settings

async def theory_test():
    username = "adheesh_test_user"
    pw = "Password123!"
    
    print(f"Creating user {username}...")
    try:
        # Create with NO email, just username
        user_payload = {
            "username": username,
            "enabled": True,
            "emailVerified": True,
        }
        uid = keycloak_client.admin.create_user(user_payload)
        keycloak_client.admin.set_user_password(uid, pw, False)
        print(f"User created: {uid}")
        
        # Test Login
        print("Testing login...")
        oidc = KeycloakOpenID(
            server_url=settings.keycloak_url,
            client_id=settings.keycloak_frontend_client_id,
            realm_name=settings.keycloak_realm
        )
        token = oidc.token(username, pw)
        print("✅ LOGIN SUCCESS!")
    except Exception as e:
        print(f"❌ FAILED: {e}")

if __name__ == "__main__":
    asyncio.run(theory_test())
