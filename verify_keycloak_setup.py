#!/usr/bin/env python3
"""
Simple test to verify your existing Keycloak setup with 3 client roles + 1 realm role.

This test will:
1. Connect to Keycloak
2. Check that you have the 3 client roles: consumer_admin, workspace_admin, workspace_user
3. Verify the platform_admin realm role exists
4. Test assigning one of the client roles to a test user
"""

import asyncio
import os
import sys

# Add backend to path
backend_path = os.path.join(os.path.dirname(__file__), 'backend')
if backend_path not in sys.path:
    sys.path.insert(0, backend_path)

def test_keycloak_connection():
    """Test basic Keycloak connection and role verification"""
    
    print("🔍 Testing Your Keycloak Setup")
    print("=" * 40)
    
    try:
        # Import after path setup
        from backend.services.profile.keycloak_client import keycloak_client_service as keycloak_client
        from config import settings
        
        # 1. Check Keycloak connection
        print("\n1️⃣ Checking Keycloak Admin Connection...")
        if not keycloak_client.admin:
            print("❌ Keycloak Admin not initialized")
            print("💡 Check your KEYCLOAK_* settings in .env file")
            return False
        
        print(f"✅ Connected to Keycloak realm: {settings.keycloak_realm}")
        print(f"✅ Using client: {settings.keycloak_backend_client_id}")
        
        # 2. Verify backend-client exists
        print("\n2️⃣ Verifying backend-client exists...")
        client_id = keycloak_client.admin.get_client_id(settings.keycloak_backend_client_id)
        if not client_id:
            print(f"❌ Client '{settings.keycloak_backend_client_id}' not found")
            return False
        print(f"✅ Found client ID: {client_id}")
        
        # 3. Check client roles
        print("\n3️⃣ Checking client roles...")
        client_roles = keycloak_client.admin.get_client_roles(client_id)
        client_role_names = [role['name'] for role in client_roles]
        print(f"✅ Found {len(client_role_names)} client roles: {client_role_names}")
        
        # 4. Verify mandatory client roles exist
        mandatory_client_roles = ['consumer_admin', 'workspace_admin', 'workspace_user']
        missing_client_roles = [role for role in mandatory_client_roles if role not in client_role_names]
        
        if missing_client_roles:
            print(f"⚠️  Missing client roles: {missing_client_roles}")
            return False
        else:
            print("✅ All 3 mandatory client roles are present:")
            for role in mandatory_client_roles:
                print(f"   • {role}")
        
        # 5. Check realm roles (including platform_admin)
        print("\n4️⃣ Checking realm roles...")
        realm_roles = keycloak_client.admin.get_realm_roles()
        realm_role_names = [role['name'] for role in realm_roles]
        print(f"✅ Found {len(realm_role_names)} realm roles: {realm_role_names}")
        
        if 'platform_admin' in realm_role_names:
            print("✅ platform_admin realm role found (will handle later)")
        else:
            print("ℹ️  platform_admin realm role not found (can be created later)")
        
        # 6. Test role assignment
        print("\n5️⃣ Testing client role assignment...")
        import uuid
        
        test_email = f"test.verify.{uuid.uuid4().hex[:8]}@example.com"
        test_password = "TestPassword123!"
        
        try:
            print(f"   Creating test user: {test_email}")
            user_id = keycloak_client.create_user(
                email=test_email,
                first_name="Test",
                last_name="Verify",
                password=test_password
            )
            print(f"✅ Created user: {user_id}")
            
            # Test assigning consumer_admin role
            print("   Testing consumer_admin role assignment...")
            success = keycloak_client.assign_client_role(user_id, "consumer_admin")
            if success:
                print("✅ Successfully assigned consumer_admin role")
                print("✅ Your Keycloak setup is working correctly!")
                return True
            else:
                print("❌ Failed to assign consumer_admin role")
                return False
                
        except Exception as e:
            print(f"❌ Error during test: {e}")
            return False
            
        finally:
            # Cleanup
            try:
                if 'user_id' in locals():
                    keycloak_client.admin.delete_user(user_id)
                    print(f"🧹 Cleaned up test user: {test_email}")
            except:
                pass
                
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("💡 Make sure you're running this from the project root directory")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def main():
    """Main function"""
    try:
        success = test_keycloak_connection()
        if success:
            print("\n🎉 Your Keycloak setup is ready!")
            print("\n📋 Current Status:")
            print("   ✅ 3 client roles: consumer_admin, workspace_admin, workspace_user")
            print("   ✅ backend-client configured correctly") 
            print("   ✅ Role assignment working")
            print("   ℹ️  platform_admin realm role can be handled later")
            print("\n💡 You can now use the API to create users with client roles")
        else:
            print("\n❌ Keycloak setup verification failed")
            print("\n🔧 Next steps:")
            print("   1. Verify Keycloak is running")
            print("   2. Check .env configuration")
            print("   3. Ensure backend-client exists in ai-platform realm")
            
    except Exception as e:
        print(f"\n💥 Test failed: {e}")

if __name__ == "__main__":
    main()