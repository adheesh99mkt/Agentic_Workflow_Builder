from keycloak import KeycloakOpenID
import sys

def test_master_login():
    # 'admin' in 'master' with 'admin123'
    print("Testing admin login in MASTER realm...")
    try:
        oidc = KeycloakOpenID(
            server_url="http://localhost:8080",
            client_id="admin-cli",
            realm_name="master"
        )
        token = oidc.token("admin", "admin123")
        print("✅ MASTER LOGIN SUCCESS!")
    except Exception as e:
        print(f"❌ MASTER LOGIN FAILED: {e}")

if __name__ == "__main__":
    test_master_login()
