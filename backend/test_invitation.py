import asyncio
import sys
from services.keycloak_client import keycloak_client

async def send_test_invite(email):
    print(f"--- Sending Test Invitation to {email} ---")
    try:
        # Calling create_user WITHOUT a password triggers the 'Invite Flow'
        # which sends 'Update Password' + 'Verify Email' actions.
        user_id = keycloak_client.create_user(
            email=email,
            first_name="Test",
            last_name="Invitee"
        )
        print(f"SUCCESS: User {email} created/found with ID: {user_id}")
        print("Check your inbox for the Keycloak invitation email!")
    except Exception as e:
        print(f"FAILED: {e}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python test_invitation.py your-email@example.com")
    else:
        target_email = sys.argv[1]
        # KeycloakManager is synchronous but let's run it clearly
        asyncio.run(send_test_invite(target_email))
