from keycloak import KeycloakOpenID
from config import settings

def test_backend_client_login():
    username = "adheesh_test_user" # The one we just created
    pw = "Password123!"
    
    print(f"Testing login via BACKEND-CLIENT for {username}...")
    try:
        oidc = KeycloakOpenID(
            server_url=settings.keycloak_url,
            client_id=settings.keycloak_backend_client_id,
            realm_name=settings.keycloak_realm,
            client_secret_key=settings.keycloak_client_secret
        )
        token = oidc.token(username, pw)
        print("✅ LOGIN SUCCESS via BACKEND CLIENT!")
    except Exception as e:
        print(f"❌ FAILED: {e}")

if __name__ == "__main__":
    test_backend_client_login()
