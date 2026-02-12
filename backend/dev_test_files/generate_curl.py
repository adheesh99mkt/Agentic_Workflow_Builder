"""
Generate CURL command for testing email
"""

from services.keycloak_client import keycloak_client
from config import settings
import json

def generate_curl_test():
    print("=" * 60)
    print("🧪 GENERATING CURL COMMAND FOR EMAIL TEST")
    print("=" * 60)
    print()
    
    if not keycloak_client.admin:
        print("❌ Keycloak admin not initialized")
        return

    # Get admin token
    try:
        # Try direct access (newer versions)
        if hasattr(keycloak_client.admin, 'token'):
            token_dict = keycloak_client.admin.token
        else:
            # Try via connection (older versions)
            token_dict = keycloak_client.admin.connection.token
            
        if isinstance(token_dict, dict):
            token = token_dict.get('access_token')
        else:
            print("❌ Cannot retrieve token dict")
            return
    except Exception as e:
        print(f"❌ Failed to get token: {e}")
        return
    
    # Get user ID
    users = keycloak_client.admin.get_users({"email": "sgs.adheesh.kv@gmail.com"})
    if not users:
        print("❌ User not found")
        return
        
    user_id = users[0]['id']
    
    # Construct URL
    realm = settings.keycloak_realm
    base_url = settings.keycloak_url
    url = f"{base_url}/admin/realms/{realm}/users/{user_id}/execute-actions-email"
    
    # Construct Query Params
    client_id = settings.keycloak_frontend_client_id
    redirect_uri = settings.client_origin_url or "http://localhost:3000"
    lifespan = 300
    
    full_url = f"{url}?client_id={client_id}&redirect_uri={redirect_uri}&lifespan={lifespan}"
    
    print("Run this command in terminal (Git Bash or WSL):")
    print()
    print(f"curl -v -X PUT '{full_url}' \\")
    print(f"  -H 'Authorization: Bearer {token}' \\")
    print("  -H 'Content-Type: application/json' \\")
    print("  -d '[\"VERIFY_EMAIL\"]'")
    print()
    
    print("If this works, python library is broken.")
    print("If this fails, Keycloak configuration is broken.")

if __name__ == "__main__":
    generate_curl_test()
