import asyncio
from services.keycloak_client import keycloak_client
from keycloak import KeycloakOpenID
from config import settings

async def trial():
    email = "test_manual_3@example.com"
    pw = "Password123!"
    
    print(f"Creating user {email}...")
    try:
        uid = keycloak_client.create_user(email, "Test", "Manual", pw)
        print(f"User created: {uid}")
        
        # Verify it
        keycloak_client.admin.update_user(uid, {"emailVerified": True})
        print("User verified.")
        
        # Test Login
        print("Testing login...")
        oidc = KeycloakOpenID(
            server_url=settings.keycloak_url,
            client_id=settings.keycloak_frontend_client_id,
            realm_name=settings.keycloak_realm
        )
        token = oidc.token(email, pw)
        print("✅ LOGIN SUCCESS!")
        print(token)
    except Exception as e:
        print(f"❌ FAILED: {e}")

if __name__ == "__main__":
    asyncio.run(trial())
