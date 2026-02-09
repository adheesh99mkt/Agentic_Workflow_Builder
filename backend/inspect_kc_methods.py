"""
Discover Keycloak Library Capabilities
"""

import inspect
import keycloak
from keycloak import KeycloakAdmin

def inspect_keycloak_admin():
    print("=" * 60)
    print(f"📦 Keycloak Python Library Version: {keycloak.__version__}")
    print("=" * 60)
    print()
    
    # Inspect KeycloakAdmin class methods
    methods = [m for m in dir(KeycloakAdmin) if not m.startswith('_')]
    
    print(f"Found {len(methods)} methods in KeycloakAdmin.")
    print("Email-related methods:")
    
    email_methods = [m for m in methods if 'email' in m.lower() or 'action' in m.lower()]
    for m in email_methods:
        # Get method signature
        try:
            method = getattr(KeycloakAdmin, m)
            sig = inspect.signature(method)
            print(f"  - {m}{sig}")
        except Exception:
            print(f"  - {m}(...)")
            
    print()
    print("User-related methods that might trigger email:")
    user_methods = [m for m in methods if 'user' in m.lower() and ('update' in m.lower() or 'create' in m.lower())]
    for m in user_methods:
        try:
            method = getattr(KeycloakAdmin, m)
            sig = inspect.signature(method)
            print(f"  - {m}{sig}")
        except Exception:
            print(f"  - {m}(...)")

if __name__ == "__main__":
    try:
        inspect_keycloak_admin()
    except Exception as e:
        print(f"Error inspecting library: {e}")
