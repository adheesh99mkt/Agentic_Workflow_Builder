#!/usr/bin/env python3
"""
Test script to verify Keycloak client role assignment for the 3 mandatory roles:
- consumer_admin
- workspace_admin  
- workspace_user

This script tests:
1. Connection to Keycloak admin
2. Client role creation/validation
3. User creation with role assignment
4. Role verification
"""

import asyncio
import uuid
from services.keycloak_client import keycloak_client
from config import settings

async def test_keycloak_client_roles():
    """Test Keycloak client role assignment functionality"""
    
    print("🔍 Testing Keycloak Client Role Assignment")
    print("=" * 50)
    
    # 1. Check Keycloak connection
    print("\n1️⃣ Checking Keycloak Admin Connection...")
    if not keycloak_client.admin:
        print("❌ Keycloak Admin not initialized")
        return False
    
    print(f"✅ Connected to Keycloak realm: {settings.keycloak_realm}")
    print(f"✅ Using client: {settings.keycloak_backend_client_id}")
    
    # 2. Verify client exists
    print("\n2️⃣ Verifying backend-client exists...")
    try:
        client_id = keycloak_client.admin.get_client_id(settings.keycloak_backend_client_id)
        if not client_id:
            print(f"❌ Client '{settings.keycloak_backend_client_id}' not found in realm '{settings.keycloak_realm}'")
            return False
        print(f"✅ Found client ID: {client_id}")
    except Exception as e:
        print(f"❌ Error getting client: {e}")
        return False
    
    # 3. Check existing client roles
    print("\n3️⃣ Checking existing client roles...")
    try:
        existing_roles = keycloak_client.admin.get_client_roles(client_id)
        role_names = [role['name'] for role in existing_roles]
        print(f"✅ Found {len(role_names)} client roles: {role_names}")
        
        # Verify mandatory roles exist
        mandatory_roles = ['consumer_admin', 'workspace_admin', 'workspace_user']
        missing_roles = [role for role in mandatory_roles if role not in role_names]
        
        if missing_roles:
            print(f"⚠️  Missing mandatory roles: {missing_roles}")
            print("💡 Run 'python scripts/setup_keycloak.py' to create missing roles")
        else:
            print("✅ All mandatory client roles are present")
            
    except Exception as e:
        print(f"❌ Error checking client roles: {e}")
        return False
    
    # 4. Test user creation with role assignment
    print("\n4️⃣ Testing user creation with client role assignment...")
    
    test_email = f"test.client.role.{uuid.uuid4().hex[:8]}@example.com"
    test_password = "TestPassword123!"
    
    try:
        print(f"   Creating test user: {test_email}")
        
        # Create user
        user_id = keycloak_client.create_user(
            email=test_email,
            first_name="Test",
            last_name="ClientRole",
            password=test_password
        )
        print(f"✅ Created user with ID: {user_id}")
        
        # Test assigning each mandatory role
        mandatory_roles = ['consumer_admin', 'workspace_admin', 'workspace_user']
        assigned_roles = []
        
        for role_name in mandatory_roles:
            print(f"   Testing role assignment: {role_name}")
            success = keycloak_client.assign_client_role(user_id, role_name)
            if success:
                assigned_roles.append(role_name)
                print(f"   ✅ Assigned role: {role_name}")
            else:
                print(f"   ❌ Failed to assign role: {role_name}")
        
        print(f"\n📊 Role Assignment Summary:")
        print(f"   Successfully assigned: {len(assigned_roles)}/{len(mandatory_roles)} roles")
        print(f"   Assigned roles: {assigned_roles}")
        
        if len(assigned_roles) == len(mandatory_roles):
            print("✅ All mandatory client roles can be assigned successfully")
            return True
        else:
            print("❌ Some mandatory roles could not be assigned")
            return False
            
    except Exception as e:
        print(f"❌ Error during user creation/role assignment: {e}")
        return False
    
    finally:
        # Cleanup: Delete test user
        try:
            if 'user_id' in locals():
                keycloak_client.admin.delete_user(user_id)
                print(f"🧹 Cleaned up test user: {test_email}")
        except Exception as cleanup_error:
            print(f"⚠️  Cleanup error: {cleanup_error}")

async def main():
    """Main test function"""
    try:
        success = await test_keycloak_client_roles()
        if success:
            print("\n🎉 All Keycloak client role tests passed!")
            print("\n📋 Summary:")
            print("   ✅ Keycloak admin connection working")
            print("   ✅ backend-client client found") 
            print("   ✅ Mandatory client roles can be assigned")
            print("   ✅ User creation with role assignment working")
        else:
            print("\n❌ Keycloak client role tests failed!")
            print("\n🔧 Troubleshooting steps:")
            print("   1. Verify Keycloak is running and accessible")
            print("   2. Check KEYCLOAK_* settings in .env file")
            print("   3. Run 'python scripts/setup_keycloak.py' to setup clients and roles")
            print("   4. Verify 'backend-client' exists in 'ai-platform' realm")
            
    except Exception as e:
        print(f"\n💥 Test execution failed: {e}")

if __name__ == "__main__":
    asyncio.run(main())