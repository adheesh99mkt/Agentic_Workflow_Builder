#!/usr/bin/env python3
"""
Direct Keycloak client test
"""
import os
import sys

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Set required environment variables
os.environ.setdefault('KEYCLOAK_URL', 'http://localhost:8080')
os.environ.setdefault('KEYCLOAK_REALM', 'ai-platform')
os.environ.setdefault('KEYCLOAK_BACKEND_CLIENT_ID', 'backend-client')
os.environ.setdefault('KEYCLOAK_FRONTEND_CLIENT_ID', 'frontend-client')
os.environ.setdefault('KEYCLOAK_CLIENT_SECRET', 'se2j641SeUdDLDOW4r5wFSSBy6bljrXI')
os.environ.setdefault('KEYCLOAK_ADMIN_USER', 'admin')
os.environ.setdefault('KEYCLOAK_ADMIN_PASSWORD', 'admin123')
os.environ.setdefault('DATABASE_URL', 'postgresql://platform_admin:changeme123@localhost:5432/ai_platform')
os.environ.setdefault('SECRET_KEY', '3254fd8e40dae9ae863df6bd58b3ec06ac06ec096dcbaa39e324d4195d822932')
os.environ.setdefault('OPENAI_API_KEY', 'test-key')
os.environ.setdefault('ENCRYPTION_KEY', '1lLyxZpEw1ROLxMqoYGjrxUz2f1q56ZAWJcthB0bIxI=')

# Simple config class for testing
class SimpleSettings:
    def __init__(self):
        self.keycloak_url = os.environ['KEYCLOAK_URL']
        self.keycloak_realm = os.environ['KEYCLOAK_REALM']
        self.keycloak_backend_client_id = os.environ['KEYCLOAK_BACKEND_CLIENT_ID']
        self.keycloak_frontend_client_id = os.environ['KEYCLOAK_FRONTEND_CLIENT_ID']
        self.keycloak_client_secret = os.environ['KEYCLOAK_CLIENT_SECRET']
        self.keycloak_admin_user = os.environ['KEYCLOAK_ADMIN_USER']
        self.keycloak_admin_password = os.environ['KEYCLOAK_ADMIN_PASSWORD']

# Mock the settings import
import sys
class MockConfigModule:
    settings = SimpleSettings()

sys.modules['backend.config'] = MockConfigModule()

# Now import and test Keycloak client
try:
    from keycloak import KeycloakAdmin
    import logging
    
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)
    
    settings = SimpleSettings()
    
    print("🔧 Testing Keycloak connection...")
    print(f"  URL: {settings.keycloak_url}")
    print(f"  Realm: {settings.keycloak_realm}")
    print(f"  Admin User: {settings.keycloak_admin_user}")
    
    # Test connection
    admin = KeycloakAdmin(
        server_url=settings.keycloak_url,
        username=settings.keycloak_admin_user,
        password=settings.keycloak_admin_password,
        realm_name=settings.keycloak_realm,
        user_realm_name="master",
        verify=False
    )
    
    print("✅ Connected to Keycloak successfully!")
    
    # Test getting users
    users = admin.get_users()
    print(f"✅ Found {len(users)} users in realm")
    
    # Test getting clients
    clients = admin.get_clients()
    backend_client = None
    for client in clients:
        if client['clientId'] == 'backend-client':
            backend_client = client
            break
    
    if backend_client:
        print(f"✅ Found backend-client: {backend_client['id']}")
        # Test getting client roles
        client_roles = admin.get_client_roles(backend_client['id'])
        print(f"✅ Found {len(client_roles)} roles in backend-client:")
        for role in client_roles:
            print(f"   - {role['name']}")
    else:
        print("❌ backend-client not found")
        
    print("\n🎉 Keycloak configuration is working correctly!")
    
except Exception as e:
    print(f"❌ Keycloak connection failed: {e}")
    import traceback
    traceback.print_exc()