#!/usr/bin/env python3
"""
Test template cloning with workspace context
"""
import requests
import json

def test_with_workspace_header():
    print("🧪 Testing Template Cloning with Workspace Header")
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
    
    # First, we need to get the user's workspace_id from the database
    print("\n2️⃣ Getting user workspace info...")
    try:
        # Query database directly to get workspace_id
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
    
    # Test template cloning with workspace header
    print("\n3️⃣ Testing Template Cloning with X-Workspace-ID header...")
    headers = {
        'Authorization': f'Bearer {access_token}',
        'X-Workspace-ID': str(workspace_id),
        'Content-Type': 'application/json'
    }
    
    try:
        clone_response = requests.post(
            "http://localhost:8000/api/v1/templates/data-analysis-basic/clone",
            headers=headers,
            json={
                "agent_name": "Test Agent with Workspace Header",
                "description": "Testing with proper workspace context"
            }
        )
        print(f"   Status: {clone_response.status_code}")
        
        if clone_response.status_code == 200:
            result = clone_response.json()
            print("   ✅ Template cloning successful!")
            print(f"   Agent ID: {result.get('agent_id')}")
            print(f"   Session ID: {result.get('session_id')}")
            print(f"   Message: {result.get('message')}")
        else:
            print(f"   ❌ Cloning failed: {clone_response.text}")
            
    except Exception as e:
        print(f"   ❌ Cloning error: {e}")

if __name__ == "__main__":
    test_with_workspace_header()