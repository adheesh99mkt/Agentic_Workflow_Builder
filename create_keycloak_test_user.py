#!/usr/bin/env python3
"""
Create a test user in Keycloak with appropriate roles
"""
import requests
import json

def get_admin_token():
    """Get admin access token"""
    url = "http://localhost:8080/realms/master/protocol/openid-connect/token"
    data = {
        'grant_type': 'password',
        'client_id': 'admin-cli',
        'username': 'admin',
        'password': 'admin123'
    }
    
    response = requests.post(url, data=data)
    if response.status_code == 200:
        return response.json()['access_token']
    else:
        raise Exception(f"Failed to get admin token: {response.text}")

def create_test_user():
    """Create a test user with assigned roles"""
    # Get admin token
    admin_token = get_admin_token()
    headers = {
        'Authorization': f'Bearer {admin_token}',
        'Content-Type': 'application/json'
    }
    
    # User data
    user_data = {
        'username': 'testuser',
        'email': 'testuser@example.com',
        'firstName': 'Test',
        'lastName': 'User',
        'enabled': True,
        'credentials': [
            {
                'type': 'password',
                'value': 'Test1234!',
                'temporary': False
            }
        ]
    }
    
    # Create user
    create_url = "http://localhost:8080/admin/realms/ai-platform/users"
    response = requests.post(create_url, headers=headers, json=user_data)
    
    if response.status_code == 201:
        print("✅ User created successfully!")
        user_location = response.headers['Location']
        user_id = user_location.split('/')[-1]
        print(f"   User ID: {user_id}")
    else:
        print(f"❌ Failed to create user: {response.text}")
        return None
    
    # Get client ID for frontend-client
    clients_url = "http://localhost:8080/admin/realms/ai-platform/clients"
    clients_response = requests.get(clients_url, headers=headers)
    clients = clients_response.json()
    
    frontend_client = next((c for c in clients if c['clientId'] == 'frontend-client'), None)
    if not frontend_client:
        print("❌ Frontend client not found")
        return None
    
    client_id = frontend_client['id']
    
    # Get available roles
    roles_url = f"http://localhost:8080/admin/realms/ai-platform/clients/{client_id}/roles"
    roles_response = requests.get(roles_url, headers=headers)
    roles = roles_response.json()
    
    print(f"\n📋 Available client roles:")
    for role in roles:
        print(f"   - {role['name']}")
    
    # Assign workspace_user role (most common for testing)
    workspace_user_role = next((r for r in roles if r['name'] == 'workspace_user'), None)
    if workspace_user_role:
        assign_role_url = f"http://localhost:8080/admin/realms/ai-platform/users/{user_id}/role-mappings/clients/{client_id}"
        role_data = [workspace_user_role]
        
        assign_response = requests.post(assign_role_url, headers=headers, json=role_data)
        if assign_response.status_code == 204:
            print("✅ Assigned workspace_user role successfully!")
        else:
            print(f"❌ Failed to assign role: {assign_response.text}")
    
    print(f"\n🎉 Test user created!")
    print(f"   Username: testuser")
    print(f"   Password: Test1234!")
    print(f"   Email: testuser@example.com")
    print(f"   Role: workspace_user")
    print(f"\nYou can now login at: http://localhost:3000/login")

if __name__ == "__main__":
    try:
        create_test_user()
    except Exception as e:
        print(f"Error: {e}")