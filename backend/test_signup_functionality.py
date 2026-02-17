#!/usr/bin/env python3
"""
Test signup functionality directly
"""
import os
import sys
import asyncio
import logging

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

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Simple config class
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

try:
    # Import Keycloak client
    from keycloak import KeycloakAdmin
    
    settings = SimpleSettings()
    
    print("🔧 Testing signup functionality...")
    print(f"  Realm: {settings.keycloak_realm}")
    print(f"  Backend Client: {settings.keycloak_backend_client_id}")
    
    # Connect to Keycloak
    admin = KeycloakAdmin(
        server_url=settings.keycloak_url,
        username=settings.keycloak_admin_user,
        password=settings.keycloak_admin_password,
        realm_name=settings.keycloak_realm,
        user_realm_name="master",
        verify=False
    )
    
    print("✅ Connected to Keycloak")
    
    # Test user creation
    test_email = "signup_test@example.com"
    test_password = "Test123!Password"
    
    print(f"📝 Creating test user: {test_email}")
    
    # Check if user already exists
    existing_users = admin.get_users({"email": test_email})
    if existing_users:
        print(f"⚠️  User {test_email} already exists, deleting...")
        for user in existing_users:
            admin.delete_user(user['id'])
    
    # Create new user
    user_payload = {
        "email": test_email,
        "username": test_email,
        "firstName": "Signup",
        "lastName": "Test",
        "enabled": True,
        "emailVerified": False
    }
    
    user_id = admin.create_user(user_payload)
    print(f"✅ User created with ID: {user_id}")
    
    # Set password
    admin.set_user_password(user_id, test_password, temporary=False)
    print("✅ Password set successfully")
    
    # Get backend client ID
    clients = admin.get_clients()
    backend_client = None
    for client in clients:
        if client['clientId'] == 'backend-client':
            backend_client = client
            break
    
    if backend_client:
        print(f"✅ Found backend-client: {backend_client['id']}")
        
        # Get client roles
        client_roles = admin.get_client_roles(backend_client['id'])
        print(f"✅ Found {len(client_roles)} roles:")
        for role in client_roles:
            print(f"   - {role['name']}")
        
        # Assign a role (workspace_user)
        workspace_user_role = None
        for role in client_roles:
            if role['name'] == 'workspace_user':
                workspace_user_role = role
                break
        
        if workspace_user_role:
            admin.assign_client_role(user_id, backend_client['id'], [workspace_user_role])
            print("✅ Assigned workspace_user role to test user")
        else:
            print("❌ workspace_user role not found")
    else:
        print("❌ backend-client not found")
    
    print("\n🎉 Signup test completed successfully!")
    print(f"📧 Test email: {test_email}")
    print(f"🔑 Test password: {test_password}")
    print("✅ You can now test the signup functionality in your application")
    
except Exception as e:
    print(f"❌ Signup test failed: {e}")
    import traceback
    traceback.print_exc()