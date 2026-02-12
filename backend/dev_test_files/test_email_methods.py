"""
Test alternative email sending methods
"""

import asyncio
from services.keycloak_client import keycloak_client

async def test_all_email_methods(email: str):
    """Test all available email sending methods"""
    
    print("=" * 60)
    print("🧪 TESTING ALL EMAIL METHODS")
    print("=" * 60)
    print()
    
    if not keycloak_client.admin:
        print("❌ Keycloak admin not initialized")
        return
    
    # Get user
    try:
        users = keycloak_client.admin.get_users({"email": email})
        if not users:
            print(f"❌ User {email} not found")
            return
        
        user = users[0]
        user_id = user['id']
        print(f"✅ User found: {user_id}")
        print(f"   Email: {user.get('email')}")
        print()
        
    except Exception as e:
        print(f"❌ Error getting user: {e}")
        return
    
    # Method 1: send_verify_email
    print("1️⃣ Testing: send_verify_email()")
    try:
        keycloak_client.admin.send_verify_email(user_id=user_id)
        print("   ✅ SUCCESS! Email sent via send_verify_email()")
        print("   Check your inbox!")
        return True
    except Exception as e:
        print(f"   ❌ FAILED: {e}")
    
    print()
    
    # Method 2: send_update_account with VERIFY_EMAIL
    print("2️⃣ Testing: send_update_account(['VERIFY_EMAIL'])")
    try:
        keycloak_client.admin.send_update_account(
            user_id=user_id,
            payload=["VERIFY_EMAIL"]
        )
        print("   ✅ SUCCESS! Email sent via send_update_account()")
        print("   Check your inbox!")
        return True
    except Exception as e:
        print(f"   ❌ FAILED: {e}")
    
    print()
    
    # Method 3: send_update_account with UPDATE_PASSWORD
    print("3️⃣ Testing: send_update_account(['UPDATE_PASSWORD'])")
    try:
        keycloak_client.admin.send_update_account(
            user_id=user_id,
            payload=["UPDATE_PASSWORD"]
        )
        print("   ✅ SUCCESS! Email sent via send_update_account()")
        print("   Check your inbox!")
        return True
    except Exception as e:
        print(f"   ❌ FAILED: {e}")
    
    print()
    
    # Method 4: Try with redirect_uri parameter
    print("4️⃣ Testing: send_verify_email() with redirect_uri")
    try:
        keycloak_client.admin.send_verify_email(
            user_id=user_id,
            redirect_uri="http://localhost:3000"
        )
        print("   ✅ SUCCESS! Email sent with redirect_uri")
        print("   Check your inbox!")
        return True
    except Exception as e:
        print(f"   ❌ FAILED: {e}")
    
    print()
    
    # Method 5: Execute actions email
    print("5️⃣ Testing: execute_actions_email()")
    try:
        # This is the raw method that send_update_account uses
        keycloak_client.admin.execute_actions_email(
            user_id=user_id,
            actions=["VERIFY_EMAIL"],
            redirect_uri="http://localhost:3000"
        )
        print("   ✅ SUCCESS! Email sent via execute_actions_email()")
        print("   Check your inbox!")
        return True
    except Exception as e:
        print(f"   ❌ FAILED: {e}")
    
    print()
    print("=" * 60)
    print("❌ ALL METHODS FAILED")
    print("=" * 60)
    print()
    print("This suggests a deeper issue with Keycloak email configuration.")
    print()
    print("Possible causes:")
    print("1. Email templates are missing or corrupted")
    print("2. Keycloak theme issue")
    print("3. SMTP connection issue (even though test worked)")
    print("4. Keycloak bug or version issue")
    print()
    print("Next steps:")
    print("1. Check Keycloak logs: docker logs ai-platform-keycloak --tail 100")
    print("2. Try restarting Keycloak: docker restart ai-platform-keycloak")
    print("3. Verify email theme: Realm Settings → Themes → Email theme")
    
    return False


async def main():
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python test_email_methods.py <email>")
        return
    
    email = sys.argv[1]
    await test_all_email_methods(email)


if __name__ == "__main__":
    asyncio.run(main())
