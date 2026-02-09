"""
Diagnostic Email Test with New User
"""

import logging
from services.keycloak_client import keycloak_client
from config import settings
import uuid
import time
import sys

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_email_with_new_user():
    print("=" * 60)
    print("🧪 DIAGNOSTIC TEST: Creating new user & sending email")
    print("=" * 60)
    print()

    if not keycloak_client.admin:
        print("❌ Keycloak admin not initialized")
        return

    # 1. Create unique test user
    from_email = "sgs.adheesh.kv@gmail.com" # Should be same as Realm FROM setting
    
    # We will try sending to this clean address
    # using a valid format to ensure parsing isn't the issue
    test_email = f"test.user.{int(time.time())}@example.com"
    
    print(f"Creating test user: {test_email}")
    
    try:
        user_id = keycloak_client.create_user(
            email=test_email,
            first_name="Test",
            last_name="User",
            password="Password123!",
            username=test_email
        )
        print(f"✅ User created: {user_id}")
        
    except Exception as e:
        print(f"❌ Failed to create user: {e}")
        return

    # 2. Test send_verify_email with client_id
    print("\nAttempt 1: send_verify_email (with client_id)")
    try:
        client_id = settings.keycloak_frontend_client_id
        redirect_uri = settings.client_origin_url or "http://localhost:3000"
        
        print(f"  Using client_id: '{client_id}'")
        print(f"  Using redirect_uri: '{redirect_uri}'")
        
        # Note: In some versions, client_id argument might be named differently or not supported
        # We checked signature: (self, user_id, client_id=None, redirect_uri=None)
        keycloak_client.admin.send_verify_email(
            user_id=user_id,
            client_id=client_id,
            redirect_uri=redirect_uri
        )
        print("  ✅ SUCCESS! send_verify_email worked")
        return True
        
    except Exception as e:
        print(f"  ❌ FAILED: {e}")
        # Print full error details if possible
        if hasattr(e, 'response_code'):
            print(f"  Status Code: {e.response_code}")
        if hasattr(e, 'response_body'):
             print(f"  Response Body: {e.response_body}")

    # 3. Test send_update_account with client_id
    print("\nAttempt 2: send_update_account (with client_id)")
    try:
        keycloak_client.admin.send_update_account(
            user_id=user_id,
            payload=['VERIFY_EMAIL'],
            client_id=client_id,
            redirect_uri=redirect_uri,
            lifespan=300
        )
        print("  ✅ SUCCESS! send_update_account worked")
        return True
        
    except Exception as e:
        print(f"  ❌ FAILED: {e}") 
        if hasattr(e, 'response_body'):
             print(f"  Response: {e.response_body}")

    # 4. Clean up
    try:
        print(f"\nCleaning up user {user_id}...")
        keycloak_client.admin.delete_user(user_id)
        print("✅ User deleted")
    except:
        pass

    return False

if __name__ == "__main__":
    test_email_with_new_user()
