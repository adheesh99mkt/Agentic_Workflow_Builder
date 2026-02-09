import asyncio
from services.keycloak_client import keycloak_client
from config import settings

async def fix_and_test_email(email):
    print(f"--- Fixing and Sending Email to {email} ---")
    if not keycloak_client.admin:
        print("KC Admin not init")
        return

    try:
        # 1. Identify User Internal ID
        users = keycloak_client.admin.get_users({"email": email})
        if not users:
            print(f"User {email} not found in Keycloak")
            return
        
        user = users[0]
        uid = user['id']
        print(f"Found User ID: {uid}")

        # 2. Force Required Action 'VERIFY_EMAIL'
        # This is more robust than just sending the email directly
        keycloak_client.admin.update_user(user_id=uid, payload={
            "requiredActions": ["VERIFY_EMAIL"],
            "emailVerified": False
        })
        print("✅ Added 'VERIFY_EMAIL' to Required Actions")

        # 3. Trigger the email
        # We'll try without redirect_uri first to see if it's the culprit
        try:
            keycloak_client.admin.send_verify_email(user_id=uid)
            print("✅ Email sent successfully (Success!)")
        except Exception as e:
            print(f"❌ Still failing send_verify_email: {e}")
            print("Trying fallback: execute_actions_email (as update_account)...")
            keycloak_client.admin.send_update_account(
                user_id=uid, 
                payload=["VERIFY_EMAIL"]
            )
            print("✅ Fallback email triggered via send_update_account")

    except Exception as e:
        print(f"CRITICAL ERROR: {e}")

if __name__ == "__main__":
    import sys
    target = sys.argv[1] if len(sys.argv) > 1 else "fetorey283@aixind.com"
    asyncio.run(fix_and_test_email(target))
