#!/usr/bin/env python3
"""
Test template cloning and agent creation workflow
"""
import requests
import json

def test_template_cloning():
    print("🧪 Testing Template Cloning and Agent Creation")
    print("=" * 50)
    
    # First, let's get a valid token for testing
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
    
    headers = {
        'Authorization': f'Bearer {access_token}',
        'Content-Type': 'application/json'
    }
    
    # 2. Test template listing
    print("\n2️⃣ Testing Template Listing...")
    try:
        templates_response = requests.get(
            "http://localhost:8000/api/v1/templates/", 
            headers=headers
        )
        print(f"   Status: {templates_response.status_code}")
        
        if templates_response.status_code == 200:
            templates = templates_response.json()
            print(f"   ✅ Found {len(templates)} templates")
            if templates:
                print("   Available templates:")
                for template in templates[:3]:  # Show first 3
                    print(f"     - {template.get('id', 'N/A')}: {template.get('name', 'N/A')}")
        else:
            print(f"   ❌ Template listing failed: {templates_response.text}")
            
    except Exception as e:
        print(f"   ❌ Template listing error: {e}")
    
    # 3. Test the specific template that was problematic
    print("\n3️⃣ Testing 'data-analysis-basic' Template...")
    try:
        template_response = requests.get(
            "http://localhost:8000/api/v1/templates/data-analysis-basic", 
            headers=headers
        )
        print(f"   Status: {template_response.status_code}")
        
        if template_response.status_code == 200:
            template = template_response.json()
            print("   ✅ Template found successfully!")
            print(f"   Name: {template.get('name')}")
            print(f"   Category: {template.get('category')}")
            print(f"   Engine Type: {template.get('engine_type')}")
        else:
            print(f"   ❌ Template not found: {template_response.text}")
            
    except Exception as e:
        print(f"   ❌ Template test error: {e}")
    
    # 4. Test template cloning (the original issue)
    print("\n4️⃣ Testing Template Cloning...")
    try:
        clone_response = requests.post(
            "http://localhost:8000/api/v1/templates/data-analysis-basic/clone",
            headers=headers,
            json={
                "agent_name": "Test Data Analysis Agent",
                "description": "Testing the cloning workflow"
            }
        )
        print(f"   Clone Status: {clone_response.status_code}")
        
        if clone_response.status_code == 200:
            result = clone_response.json()
            print("   ✅ Template cloning successful!")
            print(f"   Agent ID: {result.get('agent_id')}")
            print(f"   Session ID: {result.get('session_id')}")
            print(f"   Message: {result.get('message')}")
        elif clone_response.status_code == 400:
            error_data = clone_response.json()
            print(f"   ⚠️  Cloning validation issue: {error_data}")
        else:
            print(f"   ❌ Cloning failed: {clone_response.text}")
            
    except Exception as e:
        print(f"   ❌ Cloning error: {e}")
    
    # 5. Test agent creation endpoint
    print("\n5️⃣ Testing Agent Creation...")
    try:
        agent_data = {
            "name": "Test Agent from Template",
            "description": "Created via API test",
            "template_id": "data-analysis-basic",
            "configuration": {
                "engine_type": "analysis",
                "parameters": {
                    "tables": ["orders"],
                    "columns": ["id"]
                }
            }
        }
        
        agent_response = requests.post(
            "http://localhost:8000/api/v1/agents/",
            headers=headers,
            json=agent_data
        )
        print(f"   Agent Creation Status: {agent_response.status_code}")
        
        if agent_response.status_code == 201:
            agent_result = agent_response.json()
            print("   ✅ Agent created successfully!")
            print(f"   Agent ID: {agent_result.get('id')}")
            print(f"   Agent Name: {agent_result.get('name')}")
        else:
            print(f"   ❌ Agent creation failed: {agent_response.text}")
            
    except Exception as e:
        print(f"   ❌ Agent creation error: {e}")

if __name__ == "__main__":
    test_template_cloning()