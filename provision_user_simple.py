#!/usr/bin/env python3
"""
Simple database provisioning script for Keycloak user
Uses direct SQL queries to avoid model conflicts
"""
import asyncio
import uuid
import psycopg2
from psycopg2.extras import RealDictCursor

def get_db_connection():
    """Get database connection"""
    return psycopg2.connect(
        host="localhost",
        port=5432,
        database="ai_platform",
        user="platform_admin",
        password="changeme123"
    )

def provision_user_simple():
    """Provision user using direct SQL queries"""
    conn = get_db_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    
    try:
        print("🔍 Checking database setup...")
        
        # 1. Check if Platform workspace exists
        cursor.execute("SELECT id FROM workspaces WHERE name = 'Platform'")
        workspace = cursor.fetchone()
        
        if not workspace:
            print("❌ Platform workspace not found!")
            print("Creating Platform workspace...")
            
            workspace_id = uuid.uuid4()
            cursor.execute("""
                INSERT INTO workspaces (id, name, slug, description, status, created_at, updated_at)
                VALUES (%s, %s, %s, %s, %s, NOW(), NOW())
                RETURNING id
            """, (str(workspace_id), 'Platform', 'platform', 'Platform workspace', 'active'))
            
            workspace_id = cursor.fetchone()['id']
            print("✅ Created Platform workspace")
        else:
            workspace_id = workspace['id']
            print("✅ Found existing Platform workspace")
        
        # 2. Check if workspace_user master role exists
        cursor.execute("SELECT id FROM master_roles WHERE name = 'workspace_user'")
        master_role = cursor.fetchone()
        
        if not master_role:
            print("❌ workspace_user master role not found!")
            print("Creating workspace_user master role...")
            
            role_id = uuid.uuid4()
            cursor.execute("""
                INSERT INTO master_roles (id, name, display_name, description, created_at, updated_at)
                VALUES (%s, %s, %s, %s, NOW(), NOW())
                RETURNING id
            """, (str(role_id), 'workspace_user', 'Workspace User', 'Regular workspace user role'))
            
            master_role_id = cursor.fetchone()['id']
            print("✅ Created workspace_user master role")
        else:
            master_role_id = master_role['id']
            print("✅ Found existing workspace_user master role")
        
        # 3. Check if workspace role exists
        cursor.execute("""
            SELECT id FROM workspace_roles 
            WHERE workspace_id = %s AND master_role_id = %s
        """, (str(workspace_id), str(master_role_id)))
        workspace_role = cursor.fetchone()
        
        if not workspace_role:
            print("❌ Workspace role not found!")
            print("Creating workspace role...")
            
            ws_role_id = uuid.uuid4()
            cursor.execute("""
                INSERT INTO workspace_roles (id, workspace_id, master_role_id, is_system_role, created_at, updated_at)
                VALUES (%s, %s, %s, %s, NOW(), NOW())
                RETURNING id
            """, (str(ws_role_id), str(workspace_id), str(master_role_id), True))
            
            workspace_role_id = cursor.fetchone()['id']
            print("✅ Created workspace role")
        else:
            workspace_role_id = workspace_role['id']
            print("✅ Found existing workspace role")
        
        # 4. Check if user already exists
        keycloak_user_id = '75449af8-df1d-448d-ae94-6f4e5cd97b6d'
        cursor.execute("SELECT id, email FROM users WHERE keycloak_id = %s", (keycloak_user_id,))
        existing_user = cursor.fetchone()
        
        if existing_user:
            print(f"✅ User already exists in database: {existing_user['email']}")
            print(f"   User ID: {existing_user['id']}")
            return
        
        # 5. Create the user record
        print("Creating user record in database...")
        user_id = uuid.uuid4()
        
        cursor.execute("""
            INSERT INTO users (id, keycloak_id, email, name, workspace_id, workspace_role_id, is_active, created_at, updated_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s, NOW(), NOW())
            RETURNING id, email
        """, (str(user_id), keycloak_user_id, 'testuser@example.com', 'Test User', str(workspace_id), str(workspace_role_id), True))
        
        new_user = cursor.fetchone()
        print("✅ User provisioned successfully!")
        print(f"   Database User ID: {new_user['id']}")
        print(f"   Email: {new_user['email']}")
        print(f"   Workspace ID: {workspace_id}")
        print(f"   Workspace Role ID: {workspace_role_id}")
        
        # Commit changes
        conn.commit()
        
        # 6. Verify the setup
        print("\n🔍 Verifying setup...")
        cursor.execute("""
            SELECT u.email, w.name as workspace_name, mr.display_name as role_name
            FROM users u
            JOIN workspaces w ON u.workspace_id = w.id
            JOIN workspace_roles wr ON u.workspace_role_id = wr.id
            JOIN master_roles mr ON wr.master_role_id = mr.id
            WHERE u.keycloak_id = %s
        """, (keycloak_user_id,))
        
        verification = cursor.fetchone()
        if verification:
            print("✅ Verification successful!")
            print(f"   User email: {verification['email']}")
            print(f"   Workspace: {verification['workspace_name']}")
            print(f"   Role: {verification['role_name']}")
        else:
            print("❌ Verification failed!")
            
    except Exception as e:
        conn.rollback()
        print(f"❌ Error: {e}")
        raise
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    print("🔧 Provisioning Keycloak User in Database (Simple)")
    print("=" * 50)
    
    try:
        provision_user_simple()
        print("\n" + "=" * 50)
        print("🎉 SUCCESS! User is now provisioned in the database.")
        print("\n📋 NEXT STEPS:")
        print("1. Try logging in again at: http://localhost:3000/login")
        print("2. Use credentials:")
        print("   Username: testuser")
        print("   Password: Test1234!")
        print("3. The /users/me endpoint should now work correctly")
        print("4. You should be able to access your dashboard")
    except Exception as e:
        print(f"\n❌ Provisioning failed: {e}")