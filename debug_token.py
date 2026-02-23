#!/usr/bin/env python3
"""
Debug JWT token and workspace context issues
"""
import requests
import json
import jwt

def debug_token_and_workspace():
    print("🔍 Debugging Token and Workspace Context")
    print("=" * 50)
    
    # Get token for the user we just created
    keycloak_url = "http://localhost:8080/realms/ai-platform/protocol/openid-connect/token"
    login_data = {
        'grant_type': 'password',
        'client_id': 'frontend-client',
        'username': 'alice.smith@test.com',
        'password': 'TestPass123!'
    }
    
    try:
        token_response = requests.post(keycloak_url, data=login_data)
        if token_response.status_code == 200:
            token_data = token_response.json()
            access_token = token_data['access_token']
            print("✅ Got access token")
            
            # Decode token to see claims
            try:
                decoded = jwt.decode(access_token, options={"verify_signature": False})
                print("\n📋 Token Claims:")
                for key, value in decoded.items():
                    print(f"   {key}: {value}")
                    
                # Check for workspace-related claims
                workspace_claims = [k for k in decoded.keys() if 'workspace' in k.lower()]
                print(f"\n🔍 Workspace-related claims found: {workspace_claims}")
                
                if 'workspace_id' in decoded:
                    print(f"✅ workspace_id found: {decoded['workspace_id']}")
                else:
                    print("❌ workspace_id NOT found in token")
                    
                if 'realm_access' in decoded:
                    print(f"Realm roles: {decoded['realm_access'].get('roles', [])}")
                    
                if 'resource_access' in decoded:
                    print(f"Client roles: {decoded['resource_access']}")
                    
            except Exception as decode_err:
                print(f"❌ Error decoding token: {decode_err}")
            
            # Test the /users/me endpoint
            print("\n🧪 Testing /users/me endpoint...")
            users_me_url = "http://localhost:8000/api/v1/users/me"
            headers = {
                'Authorization': f'Bearer {access_token}',
                'Content-Type': 'application/json'
            }
            
            user_response = requests.get(users_me_url, headers=headers)
            print(f"Status: {user_response.status_code}")
            print(f"Response: {user_response.text}")
            
            # Let's also check what the backend sees
            print("\n🔍 Checking user in database directly...")
            # We'd need to query the database to see if the user exists with proper workspace
            
        else:
            print(f"❌ Failed to get token: {token_response.text}")
            
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    debug_token_and_workspace()