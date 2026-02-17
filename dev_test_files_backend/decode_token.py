from jose import jwt
import sys

def decode_token(token):
    try:
        # Decode without verification for debugging
        payload = jwt.decode(token, key="", options={"verify_signature": False})
        print(f"SUB (Keycloak ID): {payload.get('sub')}")
        print(f"EMAIL: {payload.get('email')}")
        print(f"WORKSPACE_ID (in token): {payload.get('workspace_id')}")
        print(f"CLIENT_ROLES: {payload.get('resource_access', {}).get('backend-client', {}).get('roles', [])}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        decode_token(sys.argv[1])
    else:
        print("Usage: python decode_token.py <JWT_TOKEN>")
