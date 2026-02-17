#!/usr/bin/env python3
"""
Verify Keycloak realm and client configuration
"""
import requests
import json

def get_admin_token():
    """Get admin token from Keycloak"""
    url = "http://localhost:8080/realms/master/protocol/openid-connect/token"
    data = {
        "username": "admin",
        "password": "admin123",
        "grant_type": "password",
        "client_id": "admin-cli"
    }
    
    response = requests.post(url, data=data)
    if response.status_code == 200:
        return response.json()['access_token']
    else:
        print(f"Failed to get admin token: {response.status_code}")
        print(response.text)
        return None

def get_realm_info(token, realm_name):
    """Get realm information"""
    url = f"http://localhost:8080/admin/realms/{realm_name}"
    headers = {"Authorization": f"Bearer {token}"}
    
    response = requests.get(url, headers=headers)
    if response.status_code == 200:
        return response.json()
    else:
        print(f"Failed to get realm info: {response.status_code}")
        print(response.text)
        return None

def get_clients(token, realm_name):
    """Get all clients in realm"""
    url = f"http://localhost:8080/admin/realms/{realm_name}/clients"
    headers = {"Authorization": f"Bearer {token}"}
    
    response = requests.get(url, headers=headers)
    if response.status_code == 200:
        return response.json()
    else:
        print(f"Failed to get clients: {response.status_code}")
        print(response.text)
        return None

def get_client_roles(token, realm_name, client_id):
    """Get roles for a specific client"""
    url = f"http://localhost:8080/admin/realms/{realm_name}/clients/{client_id}/roles"
    headers = {"Authorization": f"Bearer {token}"}
    
    response = requests.get(url, headers=headers)
    if response.status_code == 200:
        return response.json()
    else:
        print(f"Failed to get client roles: {response.status_code}")
        print(response.text)
        return None

def main():
    print("🔍 Verifying Keycloak Configuration...")
    print("=" * 50)
    
    # Get admin token
    token = get_admin_token()
    if not token:
        print("❌ Failed to authenticate with Keycloak")
        return
    
    print("✅ Admin authentication successful")
    
    # Check realm
    realm_info = get_realm_info(token, "ai-platform")
    if realm_info:
        print(f"✅ Realm 'ai-platform' found:")
        print(f"   Realm ID: {realm_info.get('id')}")
        print(f"   Display Name: {realm_info.get('displayName', 'N/A')}")
        print(f"   Enabled: {realm_info.get('enabled')}")
    else:
        print("❌ Realm 'ai-platform' not found")
        return
    
    # Get clients
    clients = get_clients(token, "ai-platform")
    if clients:
        print(f"\n✅ Found {len(clients)} clients in realm:")
        backend_client_id = None
        frontend_client_id = None
        
        for client in clients:
            client_id = client.get('clientId')
            print(f"   - {client_id} (ID: {client.get('id')})")
            if client_id == "backend-client":
                backend_client_id = client.get('id')
            elif client_id == "frontend-client":
                frontend_client_id = client.get('id')
        
        # Check backend-client roles
        if backend_client_id:
            print(f"\n🔍 Checking roles for backend-client...")
            roles = get_client_roles(token, "ai-platform", backend_client_id)
            if roles:
                print(f"✅ Found {len(roles)} roles:")
                for role in roles:
                    print(f"   - {role.get('name')} ({'composite' if role.get('composite') else 'simple'})")
            else:
                print("⚠️  No roles found for backend-client")
        else:
            print("❌ backend-client not found in realm")
            
        # Check frontend-client
        if frontend_client_id:
            print(f"\n✅ frontend-client found (ID: {frontend_client_id})")
        else:
            print("❌ frontend-client not found in realm")
    else:
        print("❌ No clients found in realm")

if __name__ == "__main__":
    main()