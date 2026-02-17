from services.keycloak_client import keycloak_client
from config import settings
import uuid

def debug_invite_logic(target_email):
    print(f"--- Debugging Invite for: {target_email} ---")
    
    # 1. Look up user
    users = keycloak_client.admin.get_users({"email": target_email})
    if not users:
        print(f"User {target_email} not found. Creating...")
        payload = {
            "email": target_email,
            "username": target_email,
            "enabled": True,
            "emailVerified": False
        }
        user_id = keycloak_client.admin.create_user(payload)
        print(f"Created user with ID: {user_id}")
    else:
        user_id = users[0]['id']
        print(f"Found existing user with ID: {user_id}")
        print(f"User Details: {users[0]}")

    # 2. Check Client
    cid = keycloak_client.admin.get_client_id(settings.keycloak_frontend_client_id)
    client = keycloak_client.admin.get_client(cid)
    print(f"Client Redirect URIs: {client.get('redirectUris')}")
    
    # 3. Attempt to trigger email
    print(f"Triggering execute_actions_email for UID: {user_id}...")
    try:
        keycloak_client.admin.execute_actions_email(
            user_id=user_id,
            actions=["UPDATE_PASSWORD", "VERIFY_EMAIL"],
            client_id=settings.keycloak_frontend_client_id,
            redirect_uri="http://localhost:3000"
        )
        print("✅ Keycloak returned 204 (Success).")
    except Exception as e:
        print(f"❌ Error from Keycloak: {e}")

if __name__ == "__main__":
    import sys
    target = sys.argv[1] if len(sys.argv) > 1 else "test_invite_99@example.com"
    debug_invite_logic(target)
