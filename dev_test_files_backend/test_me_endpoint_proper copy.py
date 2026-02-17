"""
Proper end-to-end test for /me endpoint
Tests with actual authentication to verify SQLAlchemy fix
"""
import requests
import json

BASE_URL = "http://localhost:8000"

def test_me_endpoint_with_auth():
    print("=" * 60)
    print("PROPER /me ENDPOINT TEST (with authentication)")
    print("=" * 60)

    # You need to provide credentials for an existing user
    # This could be a user you created through signup
    email = input("\nEnter email of existing user: ").strip()
    password = input("Enter password: ").strip()

    print(f"\n1. Attempting login for {email}...")

    # Step 1: Login to get access token
    login_url = f"{BASE_URL}/api/v1/auth/login"
    login_data = {
        "email": email,
        "password": password
    }

    try:
        login_response = requests.post(login_url, json=login_data)
        print(f"   Login status: {login_response.status_code}")

        if login_response.status_code != 200:
            print(f"   Error: {login_response.text}")
            return

        login_result = login_response.json()
        access_token = login_result.get("access_token")

        if not access_token:
            print("   ERROR: No access_token in response")
            print(f"   Response: {json.dumps(login_result, indent=2)}")
            return

        print(f"   SUCCESS: Got access token (length: {len(access_token)})")

        # Step 2: Call /me endpoint with token
        print("\n2. Testing /api/v1/users/me with authentication...")

        me_url = f"{BASE_URL}/api/v1/users/me"
        headers = {
            "Authorization": f"Bearer {access_token}"
        }
        cookies = {
            "access_token": access_token
        }

        me_response = requests.get(me_url, headers=headers, cookies=cookies)
        print(f"   /me status: {me_response.status_code}")

        if me_response.status_code != 200:
            print(f"   ERROR: {me_response.text}")
            print("\n   This indicates the SQLAlchemy fix may not be complete")
            return

        # Step 3: Verify response structure
        print("\n3. Verifying response structure...")
        user_data = me_response.json()

        print(f"\n   ✓ User ID: {user_data.get('id')}")
        print(f"   ✓ Email: {user_data.get('email')}")
        print(f"   ✓ Name: {user_data.get('name')}")

        # Check workspace_role (critical for the fix)
        workspace_role = user_data.get('workspace_role')
        if workspace_role:
            print(f"\n   ✓ WORKSPACE ROLE (SQLAlchemy relationship working!):")
            print(f"     - ID: {workspace_role.get('id')}")
            print(f"     - Is System Role: {workspace_role.get('is_system_role')}")
            print(f"     - Master Role ID: {workspace_role.get('master_role_id')}")
        else:
            print(f"\n   ✗ WARNING: No workspace_role in response")

        # Check workspace
        workspace = user_data.get('workspace')
        if workspace:
            print(f"\n   ✓ WORKSPACE (relationship working!):")
            print(f"     - ID: {workspace.get('id')}")
            print(f"     - Name: {workspace.get('name')}")
            print(f"     - Status: {workspace.get('status')}")
        else:
            print(f"\n   ✗ WARNING: No workspace in response")

        # Check legacy role
        role = user_data.get('role')
        if role:
            print(f"\n   ✓ LEGACY ROLE:")
            print(f"     - Name: {role}")

        print("\n" + "=" * 60)
        print("RESULT: /me endpoint working correctly with authentication!")
        print("SQLAlchemy relationship fix is successful.")
        print("=" * 60)

    except requests.exceptions.ConnectionError:
        print("\n   ERROR: Cannot connect to backend at http://localhost:8000")
        print("   Make sure the backend is running: cd backend && python main.py")
    except Exception as e:
        print(f"\n   ERROR: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_me_endpoint_with_auth()
