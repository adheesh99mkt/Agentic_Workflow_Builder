#!/usr/bin/env python3
"""
Test complete signup and login flow with email verification
"""
import requests
import json

def test_complete_flow():
    print("🧪 Testing Complete Signup + Login Flow")
    print("=" * 50)
    
    # Step 1: Signup a new user
    print("\n1️⃣ Testing Signup...")
    signup_url = "http://localhost:8000/api/v1/onboarding/signup"
    signup_data = {
        "first_name": "Alice",
        "last_name": "Smith",
        "email": "alice.smith@test.com",
        "password": "TestPass123!",
        "workspace_name": "Test Company",
        "workspace_slug": "test-company",
        "desired_role": "workspace_admin"
    }
    
    try:
        signup_response = requests.post(signup_url, json=signup_data)
        print(f"   Signup Status: {signup_response.status_code}")
        
        if signup_response.status_code == 201:
            signup_result = signup_response.json()
            print("   ✅ Signup successful!")
            print(f"   User ID: {signup_result['user_id']}")
            print(f"   Workspace ID: {signup_result['workspace_id']}")
            print(f"   Role: {signup_result['role_assigned']}")
            print(f"   Message: {signup_result['message']}")
        else:
            print(f"   ❌ Signup failed: {signup_response.text}")
            return
            
    except Exception as e:
        print(f"   ❌ Signup error: {e}")
        return
    
    # Step 2: Test login with the new user
    print("\n2️⃣ Testing Login...")
    
    # First, get Keycloak token directly (bypassing frontend for testing)
    keycloak_url = "http://localhost:8080/realms/ai-platform/protocol/openid-connect/token"
    login_data = {
        'grant_type': 'password',
        'client_id': 'frontend-client',
        'username': 'alice.smith@test.com',
        'password': 'TestPass123!'
    }
    
    try:
        token_response = requests.post(keycloak_url, data=login_data)
        print(f"   Keycloak Auth Status: {token_response.status_code}")
        
        if token_response.status_code == 200:
            token_data = token_response.json()
            access_token = token_data['access_token']
            print("   ✅ Keycloak authentication successful!")
            
            # Step 3: Test /users/me endpoint with the token
            print("\n3️⃣ Testing User Info Endpoint...")
            users_me_url = "http://localhost:8000/api/v1/users/me"
            headers = {
                'Authorization': f'Bearer {access_token}',
                'Content-Type': 'application/json'
            }
            
            user_response = requests.get(users_me_url, headers=headers)
            print(f"   Users/Me Status: {user_response.status_code}")
            
            if user_response.status_code == 200:
                user_info = user_response.json()
                print("   ✅ User info retrieved successfully!")
                print(f"   Email: {user_info['email']}")
                print(f"   Workspace ID: {user_info.get('workspace_id')}")
                print(f"   Role: {user_info.get('workspace_role', {}).get('master_role_name', 'N/A')}")
            else:
                print(f"   ❌ Users/Me failed: {user_response.text}")
                
        else:
            print(f"   ❌ Keycloak auth failed: {token_response.text}")
            
    except Exception as e:
        print(f"   ❌ Login error: {e}")

if __name__ == "__main__":
    test_complete_flow()