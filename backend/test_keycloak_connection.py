#!/usr/bin/env python3
"""
Test Keycloak connection directly
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Set environment variables
os.environ['KEYCLOAK_URL'] = 'http://localhost:8080'
os.environ['KEYCLOAK_REALM'] = 'ai-platform'
os.environ['KEYCLOAK_BACKEND_CLIENT_ID'] = 'backend-client'
os.environ['KEYCLOAK_FRONTEND_CLIENT_ID'] = 'frontend-client'
os.environ['KEYCLOAK_CLIENT_SECRET'] = 'se2j641SeUdDLDOW4r5wFSSBy6bljrXI'
os.environ['KEYCLOAK_ADMIN_USER'] = 'admin'
os.environ['KEYCLOAK_ADMIN_PASSWORD'] = 'admin123'
os.environ['DATABASE_URL'] = 'postgresql://platform_admin:changeme123@localhost:5432/ai_platform'
os.environ['SECRET_KEY'] = '3254fd8e40dae9ae863df6bd58b3ec06ac06ec096dcbaa39e324d4195d822932'
os.environ['OPENAI_API_KEY'] = 'test-key'
os.environ['ENCRYPTION_KEY'] = '1lLyxZpEw1ROLxMqoYGjrxUz2f1q56ZAWJcthB0bIxI='

try:
    from services.profile.keycloak_client import keycloak_client_service
    print("✅ Keycloak client imported successfully")
    print(f"Admin initialized: {keycloak_client_service.admin is not None}")
    if keycloak_client_service.admin:
        print("✅ Keycloak connection successful!")
        # Test creating a user
        try:
            user_id = keycloak_client_service.create_user(
                email="test@example.com",
                first_name="Test",
                last_name="User",
                password="Test123!"
            )
            print(f"✅ User created successfully: {user_id}")
        except Exception as e:
            print(f"⚠️  User creation test failed: {e}")
    else:
        print("❌ Keycloak admin not initialized")
except Exception as e:
    print(f"❌ Failed to import Keycloak client: {e}")
    import traceback
    traceback.print_exc()