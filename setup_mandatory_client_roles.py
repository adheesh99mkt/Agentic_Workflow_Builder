#!/usr/bin/env python3
"""
Setup script to ensure the correct client roles exist in Keycloak.

This script will:
1. Connect to Keycloak admin
2. Verify the backend-client exists
3. Create/verify the 3 mandatory client roles:
   - consumer_admin
   - workspace_admin
   - workspace_user
4. Remove any incorrect client roles
"""

import asyncio
from services.keycloak_client import keycloak_client
from config import settings

async def setup_mandatory_client_roles():
    """Setup the mandatory client roles in Keycloak"""
    
    print("🔧 Setting up Mandatory Client Roles in Keycloak")
    print("=" * 50)
    
    # 1. Check Keycloak connection
    print("\n1️⃣ Checking Keycloak Admin Connection...")
    if not keycloak_client.admin:
        print("❌ Keycloak Admin not initialized")
        print("💡 Check your KEYCLOAK_* settings in .env file")
        return False
    
    print(f"✅ Connected to Keycloak realm: {settings.keycloak_realm}")
    
    # 2. Verify backend-client exists
    print("\n2️⃣ Verifying backend-client exists...")
    try:
        client_id = keycloak_client.admin.get_client_id(settings.keycloak_backend_client_id)
        if not client_id:
            print(f"❌ Client '{settings.keycloak_backend_client_id}' not found")
            print("💡 Run 'python scripts/setup_keycloak.py' first to create the client")
            return False
        print(f"✅ Found client ID: {client_id}")
    except Exception as e:
        print(f"❌ Error getting client: {e}")
        return False
    
    # 3. Get existing client roles
    print("\n3️⃣ Checking existing client roles...")
    try:
        existing_roles = keycloak_client.admin.get_client_roles(client_id)
        existing_role_names = [role['name'] for role in existing_roles]
        print(f"✅ Found {len(existing_role_names)} existing client roles: {existing_role_names}")
    except Exception as e:
        print(f"❌ Error getting client roles: {e}")
        return False
    
    # 4. Define mandatory roles
    mandatory_roles = ['consumer_admin', 'workspace_admin', 'workspace_user']
    
    # 5. Identify roles to create/remove
    roles_to_create = [role for role in mandatory_roles if role not in existing_role_names]
    roles_to_keep = [role for role in existing_role_names if role in mandatory_roles]
    roles_to_remove = [role for role in existing_role_names if role not in mandatory_roles and role not in ['uma_protection']]
    
    print(f"\n📊 Role Analysis:")
    print(f"   Mandatory roles needed: {mandatory_roles}")
    print(f"   Roles to create: {roles_to_create}")
    print(f"   Roles to keep: {roles_to_keep}")
    print(f"   Roles to remove: {roles_to_remove}")
    
    # 6. Remove incorrect roles (except uma_protection which is system-generated)
    if roles_to_remove:
        print(f"\n4️⃣ Removing incorrect client roles...")
        for role_name in roles_to_remove:
            try:
                keycloak_client.admin.delete_client_role(client_id, role_name)
                print(f"   ✅ Removed role: {role_name}")
            except Exception as e:
                print(f"   ⚠️  Failed to remove role {role_name}: {e}")
    
    # 7. Create missing mandatory roles
    if roles_to_create:
        print(f"\n5️⃣ Creating missing mandatory client roles...")
        for role_name in roles_to_create:
            try:
                keycloak_client.admin.create_client_role(
                    client_role_id=client_id,
                    payload={
                        "name": role_name,
                        "description": f"{role_name.replace('_', ' ').title()} role for backend access"
                    }
                )
                print(f"   ✅ Created role: {role_name}")
            except Exception as e:
                print(f"   ❌ Failed to create role {role_name}: {e}")
                return False
    
    # 8. Verify all mandatory roles exist
    print(f"\n6️⃣ Verifying all mandatory roles exist...")
    try:
        final_roles = keycloak_client.admin.get_client_roles(client_id)
        final_role_names = [role['name'] for role in final_roles]
        
        missing_mandatory = [role for role in mandatory_roles if role not in final_role_names]
        
        if missing_mandatory:
            print(f"❌ Missing mandatory roles: {missing_mandatory}")
            return False
        else:
            print("✅ All mandatory client roles are present:")
            for role in mandatory_roles:
                print(f"   • {role}")
            return True
            
    except Exception as e:
        print(f"❌ Error verifying final roles: {e}")
        return False

async def main():
    """Main setup function"""
    try:
        success = await setup_mandatory_client_roles()
        if success:
            print("\n🎉 Mandatory client roles setup completed successfully!")
            print("\n📋 Summary:")
            print("   ✅ Keycloak admin connection working")
            print("   ✅ backend-client client verified")
            print("   ✅ All 3 mandatory client roles created/verified:")
            print("      • consumer_admin")
            print("      • workspace_admin") 
            print("      • workspace_user")
            print("\n💡 You can now create users with these roles via the API")
        else:
            print("\n❌ Mandatory client roles setup failed!")
            print("\n🔧 Troubleshooting steps:")
            print("   1. Verify Keycloak is running and accessible")
            print("   2. Check KEYCLOAK_* settings in .env file")
            print("   3. Run 'python scripts/setup_keycloak.py' to setup the realm and client")
            print("   4. Ensure you have admin privileges in Keycloak")
            
    except Exception as e:
        print(f"\n💥 Setup execution failed: {e}")

if __name__ == "__main__":
    asyncio.run(main())