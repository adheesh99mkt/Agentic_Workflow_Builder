"""
Debug Login Issue
Tests the actual login flow to identify why "Invalid credentials" error occurs
"""

import asyncio
import sys
from services.keycloak_client import keycloak_client
from config import settings

async def test_keycloak_user_login(email: str, password: str):
    """Test if a user can authenticate with Keycloak"""
    
    print("=" * 60)
    print("🔍 DEBUGGING LOGIN ISSUE")
    print("=" * 60)
    print()
    
    print(f"Testing login for: {email}")
    print(f"Keycloak URL: {settings.keycloak_url}")
    print(f"Realm: {settings.keycloak_realm}")
    print()
    
    # Step 1: Check if user exists in Keycloak
    print("1️⃣ Checking if user exists in Keycloak...")
    try:
        if not keycloak_client.admin:
            print("   ❌ Keycloak admin not initialized")
            return
        
        users = keycloak_client.admin.get_users({"email": email})
        if not users:
            print(f"   ❌ User {email} NOT FOUND in Keycloak")
            print("   Please create the user first via signup or Keycloak admin console")
            return
        
        user = users[0]
        print(f"   ✅ User found!")
        print(f"   User ID: {user['id']}")
        print(f"   Username: {user.get('username')}")
        print(f"   Email: {user.get('email')}")
        print(f"   Email Verified: {user.get('emailVerified', False)}")
        print(f"   Enabled: {user.get('enabled', False)}")
        print()
        
        # Check if user is enabled
        if not user.get('enabled', False):
            print("   ⚠️  User is DISABLED in Keycloak!")
            print("   Enable the user in Keycloak admin console")
            return
        
    except Exception as e:
        print(f"   ❌ Error checking user: {e}")
        return
    
    # Step 2: Test token endpoint (Direct Access Grant)
    print("2️⃣ Testing Direct Access Grant (Password Flow)...")
    print("   Note: This requires 'Direct Access Grants' to be enabled")
    print("   in the Keycloak client configuration")
    print()
    
    try:
        import httpx
        
        token_url = f"{settings.keycloak_url}/realms/{settings.keycloak_realm}/protocol/openid-connect/token"
        
        data = {
            "grant_type": "password",
            "client_id": settings.keycloak_frontend_client_id,
            "username": email,  # Keycloak accepts email as username
            "password": password,
            "scope": "openid"
        }
        
        print(f"   Token URL: {token_url}")
        print(f"   Client ID: {settings.keycloak_frontend_client_id}")
        print(f"   Username: {email}")
        print()
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                token_url,
                data=data,
                headers={"Content-Type": "application/x-www-form-urlencoded"}
            )
            
            if response.status_code == 200:
                print("   ✅ LOGIN SUCCESSFUL!")
                tokens = response.json()
                print(f"   Access Token: {tokens['access_token'][:50]}...")
                print(f"   Token Type: {tokens['token_type']}")
                print(f"   Expires In: {tokens['expires_in']} seconds")
                print()
                print("   ✅ Credentials are VALID")
                print("   ✅ Direct Access Grant is ENABLED")
                print()
                return True
            else:
                print(f"   ❌ LOGIN FAILED: {response.status_code}")
                error_data = response.json()
                print(f"   Error: {error_data.get('error')}")
                print(f"   Description: {error_data.get('error_description')}")
                print()
                
                # Provide specific guidance based on error
                if error_data.get('error') == 'invalid_grant':
                    print("   🔍 Possible causes:")
                    print("   1. Password is incorrect")
                    print("   2. User account is disabled")
                    print("   3. Email not verified (if required)")
                    print("   4. Account locked or expired")
                elif error_data.get('error') == 'unauthorized_client':
                    print("   🔍 Possible causes:")
                    print("   1. Direct Access Grants is DISABLED in Keycloak client")
                    print("   2. Client ID is incorrect")
                    print()
                    print("   To fix:")
                    print("   - Go to Keycloak Admin Console")
                    print(f"   - Clients → {settings.keycloak_frontend_client_id}")
                    print("   - Settings → Capability config")
                    print("   - Enable 'Direct access grants'")
                    print("   - Click Save")
                
                return False
                
    except Exception as e:
        print(f"   ❌ Error testing login: {e}")
        import traceback
        traceback.print_exc()
        return False


async def test_authorization_code_flow():
    """Test if Authorization Code Flow (PKCE) is properly configured"""
    
    print("=" * 60)
    print("🔍 TESTING AUTHORIZATION CODE FLOW (PKCE)")
    print("=" * 60)
    print()
    
    try:
        import httpx
        
        # Check if the authorization endpoint is accessible
        auth_url = f"{settings.keycloak_url}/realms/{settings.keycloak_realm}/protocol/openid-connect/auth"
        
        print(f"Authorization URL: {auth_url}")
        print()
        
        # Try to access the auth endpoint (should redirect or show login page)
        async with httpx.AsyncClient(follow_redirects=False) as client:
            response = await client.get(
                auth_url,
                params={
                    "client_id": settings.keycloak_frontend_client_id,
                    "response_type": "code",
                    "scope": "openid",
                    "redirect_uri": "http://localhost:3000/callback",
                    "code_challenge": "test",
                    "code_challenge_method": "S256"
                }
            )
            
            if response.status_code in [200, 302, 303]:
                print("✅ Authorization endpoint is accessible")
                print(f"   Status: {response.status_code}")
                
                if response.status_code in [302, 303]:
                    print(f"   Redirects to: {response.headers.get('Location', 'N/A')}")
                
                print()
                print("✅ PKCE flow should work")
                print("   The login redirect is properly configured")
            else:
                print(f"❌ Authorization endpoint returned: {response.status_code}")
                print(f"   Response: {response.text[:200]}")
                
    except Exception as e:
        print(f"❌ Error testing authorization flow: {e}")


async def main():
    if len(sys.argv) < 3:
        print("Usage: python debug_login.py <email> <password>")
        print()
        print("This will:")
        print("  1. Check if user exists in Keycloak")
        print("  2. Test Direct Access Grant (password flow)")
        print("  3. Test Authorization Code Flow (PKCE)")
        print()
        return
    
    email = sys.argv[1]
    password = sys.argv[2]
    
    # Test direct login
    success = await test_keycloak_user_login(email, password)
    
    print()
    
    # Test authorization code flow
    await test_authorization_code_flow()
    
    print()
    print("=" * 60)
    print("📊 SUMMARY")
    print("=" * 60)
    print()
    
    if success:
        print("✅ User credentials are VALID")
        print("✅ Keycloak is configured correctly")
        print()
        print("If login still fails in the app:")
        print("  1. Check browser console for errors")
        print("  2. Check backend logs")
        print("  3. Verify redirect URIs match exactly")
        print("  4. Ensure PKCE is enabled (S256)")
    else:
        print("❌ Login test FAILED")
        print()
        print("Next steps:")
        print("  1. Verify the password is correct")
        print("  2. Check if user is enabled in Keycloak")
        print("  3. Enable 'Direct Access Grants' in Keycloak client")
        print("  4. Check Keycloak logs: docker logs keycloak")


if __name__ == "__main__":
    asyncio.run(main())
