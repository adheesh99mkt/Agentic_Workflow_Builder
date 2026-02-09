"""
Generate CURL command by authenticating fresh
"""
from keycloak import KeycloakOpenID
from config import settings
import sys

def generate_curl_fresh():
    print("=" * 60)
    print("🧪 GENERATING CURL COMMAND (FRESH AUTH)")
    print("=" * 60)
    print()
    
    # Init OpenID client
    keycloak_openid = KeycloakOpenID(
        server_url=settings.keycloak_url + "/",
        client_id="admin-cli",
        realm_name="master",
        verify=True
    )

    try:
        # Get Token
        token = keycloak_openid.token(
            settings.keycloak_admin_user,
            settings.keycloak_admin_password
        )
        access_token = token['access_token']
        print("✅ Got Admin Token")
        
        # User ID needs to be looked up.
        # Since we can't easily do it without full admin client, 
        # let's assume the user knows it or we hardcode the one we saw earlier?
        # Step 229 showed user ID: f8df579e-aa36-4b93-9e6f-005257d033cd
        user_id = "f8df579e-aa36-4b93-9e6f-005257d033cd" 
        
        # Construct URL
        realm = settings.keycloak_realm
        base_url = settings.keycloak_url
        url = f"{base_url}/admin/realms/{realm}/users/{user_id}/execute-actions-email"
        
        # Construct Query Params
        client_id = settings.keycloak_frontend_client_id
        redirect_uri = settings.client_origin_url or "http://localhost:3000"
        
        full_url = f"{url}?client_id={client_id}&redirect_uri={redirect_uri}&lifespan=300"
        
        print("\n👇 RUN THIS COMMAND IN TERMINAL 👇")
        print("-" * 60)
        print(f"curl -v -X PUT '{full_url}' \\")
        print(f"  -H 'Authorization: Bearer {access_token}' \\")
        print("  -H 'Content-Type: application/json' \\")
        print("  -d '[\"VERIFY_EMAIL\"]'")
        print("-" * 60)
        
    except Exception as e:
        print(f"❌ Failed: {e}")

if __name__ == "__main__":
    generate_curl_fresh()
