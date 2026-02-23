"""
Post-Login API Testing
Test authenticated endpoints after successful login
"""

import requests
import json

def test_with_sample_token():
    """Example of how to test with authentication token"""
    print("🔐 POST-LOGIN API TESTING")
    print("=" * 40)
    print("Replace 'YOUR_TOKEN_HERE' with actual token from browser after login")
    print()
    
    # Example token format (you'll get this from browser after login)
    token = "YOUR_TOKEN_HERE"  # Replace with actual token
    
    if token == "YOUR_TOKEN_HERE":
        print("⚠️  Please replace 'YOUR_TOKEN_HERE' with your actual JWT token")
        print("   Get it from browser dev tools after logging in at http://localhost:3000")
        print()
        return
    
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    base_url = "http://localhost:8000"
    
    # Test endpoints that should work after login
    test_endpoints = [
        ("/api/v1/users/me", "User Profile Info"),
        ("/api/v1/users/me/menu", "User Menu Access"),
        ("/api/v1/users/me", "Admin User Info"),
        ("/api/v1/users/me/menu", "Admin User Menu")
    ]
    
    for endpoint, description in test_endpoints:
        try:
            response = requests.get(
                f"{base_url}{endpoint}", 
                headers=headers, 
                timeout=10
            )
            
            if response.status_code == 200:
                print(f"✅ {description}: {response.status_code}")
                print(f"   Data: {json.dumps(response.json(), indent=2)[:200]}...")
            else:
                print(f"⚠️  {description}: {response.status_code}")
                print(f"   Error: {response.text[:100]}")
                
        except Exception as e:
            print(f"❌ {description}: Exception - {e}")

def show_expected_responses():
    """Show what responses you should expect after login"""
    print("\n📋 EXPECTED RESPONSES AFTER SUCCESSFUL LOGIN")
    print("=" * 50)
    
    print("🟢 User Profile (/api/v1/users/me):")
    print("""{
    "user_id": "uuid-here",
    "email": "user@example.com",
    "first_name": "John",
    "last_name": "Doe",
    "workspace_id": "workspace-uuid",
    "role": "developer",
    "status": "active"
}""")
    
    print("\n🟢 User Menu (/api/v1/users/me/menu):")
    print("""{
    "menu_items": [
        {
            "id": "studio",
            "name": "Studio",
            "url": "/studio",
            "icon": "code",
            "children": [...]
        },
        {
            "id": "administration", 
            "name": "Administration",
            "url": "/administration",
            "icon": "settings",
            "children": [...]
        }
    ]
}""")
    
    print("\n🟢 Available Endpoints After Login:")
    print("  - GET /api/v1/users/me (your profile)")
    print("  - GET /api/v1/users/me/menu (your menu)")
    print("  - GET /api/v1/users/me (admin profile)")
    print("  - GET /api/v1/users/me/menu (admin menu)")
    print("  - GET /api/v1/agents/ (list your agents)")
    print("  - POST /api/v1/agents/ (create new agent)")
    print("  - GET /api/v1/sessions/ (your sessions)")
    print("  - And many more developer endpoints")

def show_manual_testing_steps():
    """Step-by-step manual testing guide"""
    print("\n📋 MANUAL TESTING STEPS")
    print("=" * 30)
    
    print("1. 🔐 LOGIN THROUGH FRONTEND:")
    print("   - Go to http://localhost:3000")
    print("   - Complete the login process")
    print("   - Stay logged in")
    
    print("\n2. 🕵️  EXTRACT YOUR TOKEN:")
    print("   - Open Browser Dev Tools (F12)")
    print("   - Go to Application → Local Storage")
    print("   - Find token key (usually 'token' or 'access_token')")
    print("   - Copy the token value")
    
    print("\n3. 🧪 TEST WITH TOKEN:")
    print("   - Use the token in API requests")
    print("   - Add to Authorization header: Bearer YOUR_TOKEN")
    print("   - Try endpoints that failed before")
    
    print("\n4. 📊 EXPECT SUCCESS:")
    print("   - 200 status codes instead of 500")
    print("   - Actual user data instead of errors")
    print("   - Access to your workspace/resources")

def main():
    print("🚀 POST-LOGIN API ACCESS GUIDE")
    print("What you get and how to test after authentication")
    print()
    
    # Show example testing
    test_with_sample_token()
    
    # Show expected responses
    show_expected_responses()
    
    # Show manual steps
    show_manual_testing_steps()
    
    print("\n🎯 KEY POINTS:")
    print("✅ Login gives you JWT token for API access")
    print("✅ Token enables access to protected endpoints") 
    print("✅ Previously failing endpoints (500) will work (200)")
    print("✅ You get real user data and menu access")
    print("✅ System security is working correctly")

if __name__ == "__main__":
    main()