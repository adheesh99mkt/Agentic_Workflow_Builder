import asyncio
import logging
from services.email_service import email_service
from services.keycloak_client import keycloak_client
from config import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def debug_email(email):
    print(f"--- Debugging Email for {email} ---")
    
    # 1. Check SMTP config
    realm = keycloak_client.admin.get_realm(settings.keycloak_realm)
    smtp = realm.get('smtpServer', {})
    print(f"SMTP Config: {smtp}")
    
    # 2. Check if user exists
    user_id = email_service._find_user_id_by_email(email)
    print(f"User ID: {user_id}")
    
    if not user_id:
        print("User not found in Keycloak.")
        return

    # 3. Try to send verification email
    print("Attempting to send verification email...")
    success = await email_service.send_verification_email(email)
    
    if success:
        print("✅ Success: Keycloak reported email sent.")
    else:
        print("❌ Error: Keycloak failed to send email. Check SMTP settings in Keycloak Console.")

if __name__ == "__main__":
    import sys
    test_email = sys.argv[1] if len(sys.argv) > 1 else "sgs.adheesh.kv@gmail.com"
    asyncio.run(debug_email(test_email))
