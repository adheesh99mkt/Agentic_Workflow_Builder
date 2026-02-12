import asyncio
import uuid
from services.keycloak_client import keycloak_client
from config import settings

async def test_kc_user(email):
    print(f"Checking Keycloak for: {email}")
    if not keycloak_client.admin:
        print("Keycloak Admin is not initialized!")
        return

    try:
        users = keycloak_client.admin.get_users({"email": email})
        if not users:
            print(f"User {email} NOT found in Keycloak.")
            return
        
        user = users[0]
        user_id = user['id']
        print(f"User found! ID: {user_id}")
        print(f"Username: {user['username']}")
        print(f"Email Verified: {user.get('emailVerified')}")
        
        # Try sending the email again manually to see the error
        print("\nAttempting to re-send verification email...")
        try:
            keycloak_client.admin.send_verify_email(
                user_id=user_id,
                client_id=settings.keycloak_frontend_client_id,
                redirect_uri=f"{settings.client_origin_url}/login"
            )
            print("Successfully sent email (according to Keycloak).")
        except Exception as e:
            print(f"FAILED to send email: {e}")

    except Exception as e:
        print(f"Error during check: {e}")

if __name__ == "__main__":
    import sys
    email = sys.argv[1] if len(sys.argv) > 1 else "audit.manager@acme.com"
    asyncio.run(test_kc_user(email))
