from keycloak import KeycloakOpenID
from config import settings
import sys

def test_user_login(username, password):
    print(f"Testing login for {username} in realm {settings.keycloak_realm}...")
    try:
        oidc = KeycloakOpenID(
            server_url=settings.keycloak_url,
            client_id=settings.keycloak_frontend_client_id,
            realm_name=settings.keycloak_realm,
            client_secret_key=None # It's a public client
        )
        token = oidc.token(username, password)
        print("✅ LOGIN SUCCESS!")
        print("Token keys:", token.keys())
    except Exception as e:
        print(f"❌ LOGIN FAILED: {e}")

if __name__ == "__main__":
    email = sys.argv[1] if len(sys.argv) > 1 else "fetorey283@aixind.com"
    pw = sys.argv[2] if len(sys.argv) > 2 else "password123" # Use what you used in signup
    test_user_login(email, pw)
