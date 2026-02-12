"""Quick script to decode and check JWT token"""
import sys
from jose import jwt

if len(sys.argv) < 2:
    print("Usage: python test_token.py <your_access_token>")
    sys.exit(1)

token = sys.argv[1]
decoded = jwt.decode(token, options={"verify_signature": False})

print("=" * 60)
print("TOKEN PAYLOAD")
print("=" * 60)
print(f"\nUser ID (sub): {decoded.get('sub')}")
print(f"Email: {decoded.get('email')}")
print(f"Username: {decoded.get('preferred_username')}")

print("\n--- RESOURCE ACCESS (Client Roles) ---")
resource_access = decoded.get('resource_access', {})
for client, data in resource_access.items():
    print(f"\nClient: {client}")
    print(f"  Roles: {data.get('roles', [])}")

print("\n--- REALM ACCESS (Realm Roles) ---")
realm_access = decoded.get('realm_access', {})
print(f"Roles: {realm_access.get('roles', [])}")
print("=" * 60)
