#!/usr/bin/env python3
"""
Debug token verification process
"""
import requests
import json

def debug_token_verification():
    print("🔍 Debugging Token Verification Process")
    print("=" * 50)
    
    # Get authentication token
    print("\n1️⃣ Getting authentication token...")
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
            access_token = token_response.json()['access_token']
            print("✅ Authentication successful")
        else:
            print(f"❌ Authentication failed: {token_response.text}")
            return
    except Exception as e:
        print(f"❌ Auth error: {e}")
        return
    
    # Get user workspace info
    print("\n2️⃣ Getting user workspace info...")
    try:
        import psycopg2
        conn = psycopg2.connect(
            host="localhost",
            port=5432,
            database="ai_platform",
            user="platform_admin",
            password="changeme123"
        )
        cursor = conn.cursor()
        cursor.execute("""
            SELECT u.workspace_id, w.name as workspace_name
            FROM users u
            JOIN workspaces w ON u.workspace_id = w.id
            WHERE u.email = 'alice.smith@test.com'
        """)
        result = cursor.fetchone()
        if result:
            workspace_id, workspace_name = result
            print(f"✅ Found workspace: {workspace_name} (ID: {workspace_id})")
        else:
            print("❌ No workspace found for user")
            return
        cursor.close()
        conn.close()
    except Exception as e:
        print(f"❌ Database error: {e}")
        return
    
    # Test the /users/me endpoint with workspace header to see what token_data looks like
    print("\n3️⃣ Testing /users/me endpoint with workspace header...")
    headers = {
        'Authorization': f'Bearer {access_token}',
        'X-Workspace-ID': str(workspace_id),
        'Content-Type': 'application/json'
    }
    
    try:
        users_response = requests.get(
            "http://localhost:8000/api/v1/users/me",
            headers=headers
        )
        print(f"   Status: {users_response.status_code}")
        print(f"   Response: {users_response.text}")
    except Exception as e:
        print(f"   ❌ Users/me error: {e}")
    
    # Test a direct call to see if we can bypass the workspace middleware
    print("\n4️⃣ Testing direct database query...")
    try:
        conn = psycopg2.connect(
            host="localhost",
            port=5432,
            database="ai_platform",
            user="platform_admin",
            password="changeme123"
        )
        cursor = conn.cursor()
        cursor.execute("""
            SELECT u.id, u.email, u.workspace_id, w.name as workspace_name
            FROM users u
            JOIN workspaces w ON u.workspace_id = w.id
            WHERE u.email = 'alice.smith@test.com'
        """)
        result = cursor.fetchone()
        if result:
            user_id, email, ws_id, ws_name = result
            print(f"✅ Database user info:")
            print(f"   User ID: {user_id}")
            print(f"   Email: {email}")
            print(f"   Workspace ID: {ws_id}")
            print(f"   Workspace Name: {ws_name}")
        cursor.close()
        conn.close()
    except Exception as e:
        print(f"❌ Direct DB query error: {e}")

if __name__ == "__main__":
    debug_token_verification()