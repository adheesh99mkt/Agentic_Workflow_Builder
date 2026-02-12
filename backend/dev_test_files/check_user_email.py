"""
Check user email configuration in Keycloak
"""

import asyncio
from services.keycloak_client import keycloak_client

async def check_user_email(email: str):
    """Check user's email configuration"""
    
    print("=" * 60)
    print("🔍 CHECKING USER EMAIL CONFIGURATION")
    print("=" * 60)
    print()
    
    if not keycloak_client.admin:
        print("❌ Keycloak admin not initialized")
        return
    
    try:
        # Get user
        users = keycloak_client.admin.get_users({"email": email})
        if not users:
            print(f"❌ User {email} not found")
            return
        
        user = users[0]
        
        print("User Details:")
        print(f"  ID: {user.get('id')}")
        print(f"  Username: {user.get('username')}")
        print(f"  Email: {user.get('email')}")
        print(f"  Email Verified: {user.get('emailVerified')}")
        print(f"  Enabled: {user.get('enabled')}")
        print(f"  First Name: {user.get('firstName', '(not set)')}")
        print(f"  Last Name: {user.get('lastName', '(not set)')}")
        print()
        
        # Check if email field is actually set
        if not user.get('email'):
            print("⚠️  WARNING: User's email field is EMPTY!")
            print("   This might be why Keycloak says 'Please provide a valid address'")
            print()
            print("   Fix:")
            print("   1. Go to Keycloak Admin Console")
            print("   2. Users → Find user")
            print("   3. Details tab → Email field")
            print("   4. Enter email address")
            print("   5. Click Save")
            return
        
        # Check email format
        if '@' not in user.get('email', ''):
            print("⚠️  WARNING: User's email is not in valid format!")
            print(f"   Current email: {user.get('email')}")
            print("   Must contain '@' symbol")
            return
        
        print("✅ User email looks valid")
        print()
        
        # Check required actions
        required_actions = user.get('requiredActions', [])
        if required_actions:
            print(f"Required Actions: {', '.join(required_actions)}")
        else:
            print("Required Actions: None")
        
        print()
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()


async def main():
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python check_user_email.py <email>")
        return
    
    email = sys.argv[1]
    await check_user_email(email)


if __name__ == "__main__":
    asyncio.run(main())
