#!/usr/bin/env python3
"""
Test agent confirmation and activation workflow
"""
import requests
import json

def test_agent_confirmation():
    print("🧪 Testing Agent Confirmation Workflow")
    print("=" * 45)
    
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
    
    # Get the latest session
    print("\n2️⃣ Getting latest session...")
    import psycopg2
    conn = psycopg2.connect(
        host='localhost', 
        port=5432, 
        database='ai_platform', 
        user='platform_admin', 
        password='changeme123'
    )
    cursor = conn.cursor()
    cursor.execute("""
        SELECT s.id as session_id, a.id as agent_id, a.name, u.workspace_id
        FROM agent_sessions s 
        JOIN agents a ON s.agent_id = a.id 
        JOIN users u ON s.user_id = u.id
        WHERE a.status = 'draft' 
        AND u.email = 'alice.smith@test.com'
        ORDER BY s.created_at DESC 
        LIMIT 1
    """)
    
    result = cursor.fetchone()
    if not result:
        print("❌ No draft agents with sessions found for this user")
        return
    
    session_id, agent_id, agent_name, workspace_id = result
    print(f"Session ID: {session_id}")
    print(f"Agent ID: {agent_id}")
    print(f"Agent Name: {agent_name}")
    print(f"Workspace ID: {workspace_id}")
    
    cursor.close()
    conn.close()
    
    # Test agent confirmation with activation
    print("\n3️⃣ Testing agent confirmation with activation...")
    headers = {
        'Authorization': f'Bearer {access_token}',
        'X-Workspace-ID': str(workspace_id),
        'Content-Type': 'application/json'
    }
    
    confirm_data = {
        "activate": True
    }
    
    try:
        response = requests.post(
            f"http://localhost:8000/api/v1/sessions/{session_id}/confirm",
            headers=headers,
            json=confirm_data,
            timeout=30
        )
        
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Agent confirmation successful!")
            print(f"Agent ID: {result.get('agent_id')}")
            print(f"Agent Name: {result.get('agent_name')}")
            print(f"Is Active: {result.get('is_active')}")
            print(f"Message: {result.get('message')}")
            
            # Verify the agent is now active
            verify_agent_status(agent_id, access_token)
            return True
        else:
            print(f"❌ Confirmation failed: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Request failed: {e}")
        return False

def verify_agent_status(agent_id, access_token):
    """Verify that the agent status is now active"""
    print(f"\n4️⃣ Verifying agent status...")
    
    try:
        headers = {'Authorization': f'Bearer {access_token}'}
        response = requests.get(f"http://localhost:8000/api/v1/agents/{agent_id}", headers=headers)
        
        if response.status_code == 200:
            agent_data = response.json()
            status = agent_data.get('status')
            print(f"Agent Status: {status}")
            
            if status == 'active':
                print("✅ SUCCESS: Agent is now active!")
            else:
                print(f"❌ ISSUE: Agent is still {status}")
        else:
            print(f"❌ Failed to get agent details: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Verification error: {e}")

if __name__ == "__main__":
    test_agent_confirmation()