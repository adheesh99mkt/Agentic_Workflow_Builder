"""
Debug Email Sending Issue
Tests email sending and identifies why it's failing
"""

import asyncio
import sys
from services.keycloak_client import keycloak_client
from config import settings

async def debug_email_sending(email: str):
    """Debug why email sending is failing"""
    
    print("=" * 60)
    print("🔍 DEBUGGING EMAIL SENDING")
    print("=" * 60)
    print()
    
    # Step 1: Check Keycloak connection
    print("1️⃣ Checking Keycloak Connection...")
    if not keycloak_client.admin:
        print("   ❌ Keycloak admin not initialized")
        print("   Check KEYCLOAK_URL, KEYCLOAK_ADMIN_USER, KEYCLOAK_ADMIN_PASSWORD")
        return False
    print("   ✅ Keycloak admin connected")
    print()
    
    # Step 2: Check if user exists
    print(f"2️⃣ Checking if user {email} exists...")
    try:
        users = keycloak_client.admin.get_users({"email": email})
        if not users:
            print(f"   ❌ User {email} not found")
            print("   Creating test user...")
            
            # Create test user
            try:
                user_id = keycloak_client.admin.create_user({
                    "email": email,
                    "username": email,
                    "enabled": True,
                    "emailVerified": False,
                    "firstName": "Test",
                    "lastName": "User"
                })
                print(f"   ✅ Test user created: {user_id}")
                
                # Set password
                keycloak_client.admin.set_user_password(
                    user_id=user_id,
                    password="Test123!",
                    temporary=False
                )
                print("   ✅ Password set: Test123!")
                
                # Refresh user list
                users = keycloak_client.admin.get_users({"email": email})
                
            except Exception as e:
                print(f"   ❌ Failed to create user: {e}")
                return False
        
        user = users[0]
        user_id = user['id']
        print(f"   ✅ User found: {user_id}")
        print(f"   Email: {user.get('email')}")
        print(f"   Email Verified: {user.get('emailVerified', False)}")
        print()
        
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False
    
    # Step 3: Check SMTP configuration
    print("3️⃣ Checking SMTP Configuration...")
    print("   Note: Cannot check SMTP config via API")
    print("   Please verify manually in Keycloak Admin Console:")
    print("   - Realm Settings → Email tab")
    print("   - Ensure all fields are filled")
    print("   - Click 'Test connection' button")
    print()
    
    # Step 4: Test send_verify_email
    print("4️⃣ Testing send_verify_email()...")
    try:
        keycloak_client.admin.send_verify_email(user_id=user_id)
        print("   ✅ send_verify_email() called successfully")
        print("   Check your email inbox (and spam folder)")
        print()
        return True
    except Exception as e:
        print(f"   ❌ send_verify_email() failed: {e}")
        print()
        print("   Common causes:")
        print("   1. SMTP not configured in Keycloak")
        print("   2. SMTP credentials incorrect")
        print("   3. SMTP server blocking connection")
        print("   4. Email template missing")
        print()
        
        # Try alternative method
        print("5️⃣ Trying alternative: send_update_account()...")
        try:
            keycloak_client.admin.send_update_account(
                user_id=user_id,
                payload=["VERIFY_EMAIL"]
            )
            print("   ✅ send_update_account() called successfully")
            print("   Check your email inbox (and spam folder)")
            print()
            return True
        except Exception as e2:
            print(f"   ❌ send_update_account() also failed: {e2}")
            print()
            
            # Check Keycloak logs
            print("   📋 Check Keycloak logs for details:")
            print("   docker logs keycloak | grep -i mail")
            print("   docker logs keycloak | grep -i smtp")
            print("   docker logs keycloak | grep -i email")
            print()
            
            return False


async def test_smtp_directly():
    """Test SMTP connection directly (if credentials available)"""
    
    print("=" * 60)
    print("🔍 TESTING SMTP DIRECTLY")
    print("=" * 60)
    print()
    
    print("This would require SMTP credentials from environment")
    print("Keycloak stores SMTP config in its database, not accessible via API")
    print()
    print("To test SMTP:")
    print("1. Go to Keycloak Admin Console")
    print("2. Realm Settings → Email")
    print("3. Click 'Test connection'")
    print("4. Enter a test email address")
    print("5. Check if email is received")
    print()


async def check_keycloak_email_settings():
    """Provide guidance on checking email settings"""
    
    print("=" * 60)
    print("📧 KEYCLOAK EMAIL CONFIGURATION CHECKLIST")
    print("=" * 60)
    print()
    
    print("Go to Keycloak Admin Console:")
    print(f"  URL: {settings.keycloak_url}/admin")
    print(f"  Realm: {settings.keycloak_realm}")
    print()
    
    print("Navigate to: Realm Settings → Email")
    print()
    
    print("Required fields:")
    print("  ✓ From: <email address>")
    print("  ✓ From display name: <name>")
    print("  ✓ Host: <smtp.example.com>")
    print("  ✓ Port: <587 for TLS, 465 for SSL>")
    print("  ✓ Encryption: Enable StartTLS (for port 587)")
    print("  ✓ Authentication: ON")
    print("  ✓ Username: <smtp username>")
    print("  ✓ Password: <smtp password>")
    print()
    
    print("Common SMTP providers:")
    print()
    print("Gmail:")
    print("  Host: smtp.gmail.com")
    print("  Port: 587")
    print("  Username: your-email@gmail.com")
    print("  Password: <App Password - NOT regular password>")
    print("  Note: Must enable 2FA and generate App Password")
    print()
    
    print("SendGrid:")
    print("  Host: smtp.sendgrid.net")
    print("  Port: 587")
    print("  Username: apikey")
    print("  Password: <SendGrid API Key>")
    print()
    
    print("AWS SES:")
    print("  Host: email-smtp.us-east-1.amazonaws.com")
    print("  Port: 587")
    print("  Username: <SMTP Username>")
    print("  Password: <SMTP Password>")
    print()


async def main():
    if len(sys.argv) < 2:
        print("Usage: python debug_email.py <email>")
        print()
        print("This will:")
        print("  1. Check if user exists (create if not)")
        print("  2. Test email sending")
        print("  3. Provide troubleshooting guidance")
        print()
        return
    
    email = sys.argv[1]
    
    # Test email sending
    success = await debug_email_sending(email)
    
    print()
    
    # Show SMTP configuration guidance
    await check_keycloak_email_settings()
    
    print()
    print("=" * 60)
    print("📊 SUMMARY")
    print("=" * 60)
    print()
    
    if success:
        print("✅ Email sending API call succeeded")
        print()
        print("If you still don't receive emails:")
        print("  1. Check spam/junk folder")
        print("  2. Verify SMTP credentials in Keycloak")
        print("  3. Check Keycloak logs: docker logs keycloak | grep -i mail")
        print("  4. Test SMTP connection in Keycloak Admin Console")
    else:
        print("❌ Email sending FAILED")
        print()
        print("Action items:")
        print("  1. Configure SMTP in Keycloak (see checklist above)")
        print("  2. Test connection in Keycloak Admin Console")
        print("  3. Check Keycloak logs for errors")
        print("  4. Verify SMTP credentials are correct")


if __name__ == "__main__":
    asyncio.run(main())
