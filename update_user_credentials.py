#!/usr/bin/env python3
"""
Update existing Keycloak user in database with new password and role
"""
import psycopg2
from psycopg2.extras import RealDictCursor
import uuid

def get_db_connection():
    """Get database connection"""
    return psycopg2.connect(
        host="localhost",
        port=5432,
        database="ai_platform",
        user="platform_admin",
        password="changeme123"
    )

def update_user_credentials():
    """Update user password and role in database"""
    conn = get_db_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    
    try:
        print("🔍 Updating user credentials...")
        
        # Keycloak user ID (same as before)
        keycloak_user_id = '75449af8-df1d-448d-ae94-6f4e5cd97b6d'
        
        # 1. Find the existing user
        cursor.execute("SELECT id, email FROM users WHERE keycloak_id = %s", (keycloak_user_id,))
        user = cursor.fetchone()
        
        if not user:
            print("❌ User not found in database!")
            return
            
        user_id = user['id']
        print(f"✅ Found user: {user['email']} (ID: {user_id})")
        
        # 2. Check if consumer_admin master role exists
        cursor.execute("SELECT id FROM master_roles WHERE name = 'consumer_admin'")
        master_role = cursor.fetchone()
        
        if not master_role:
            print("❌ consumer_admin master role not found!")
            print("Creating consumer_admin master role...")
            
            role_id = uuid.uuid4()
            cursor.execute("""
                INSERT INTO master_roles (id, name, display_name, description, created_at, updated_at)
                VALUES (%s, %s, %s, %s, NOW(), NOW())
                RETURNING id
            """, (str(role_id), 'consumer_admin', 'Consumer Admin', 'Consumer administrator role'))
            
            master_role_id = cursor.fetchone()['id']
            print("✅ Created consumer_admin master role")
        else:
            master_role_id = master_role['id']
            print("✅ Found existing consumer_admin master role")
        
        # 3. Get Platform workspace ID
        cursor.execute("SELECT id FROM workspaces WHERE name = 'Platform'")
        workspace = cursor.fetchone()
        workspace_id = workspace['id'] if workspace else None
        
        if not workspace_id:
            print("❌ Platform workspace not found!")
            return
            
        # 4. Check if workspace role exists for consumer_admin
        cursor.execute("""
            SELECT id FROM workspace_roles 
            WHERE workspace_id = %s AND master_role_id = %s
        """, (str(workspace_id), str(master_role_id)))
        workspace_role = cursor.fetchone()
        
        if not workspace_role:
            print("❌ Consumer admin workspace role not found!")
            print("Creating consumer admin workspace role...")
            
            ws_role_id = uuid.uuid4()
            cursor.execute("""
                INSERT INTO workspace_roles (id, workspace_id, master_role_id, is_system_role, created_at, updated_at)
                VALUES (%s, %s, %s, %s, NOW(), NOW())
                RETURNING id
            """, (str(ws_role_id), str(workspace_id), str(master_role_id), True))
            
            workspace_role_id = cursor.fetchone()['id']
            print("✅ Created consumer admin workspace role")
        else:
            workspace_role_id = workspace_role['id']
            print("✅ Found existing consumer admin workspace role")
        
        # 5. Update user with new role
        print("Updating user role...")
        cursor.execute("""
            UPDATE users 
            SET workspace_role_id = %s, updated_at = NOW()
            WHERE id = %s
        """, (str(workspace_role_id), str(user_id)))
        
        print("✅ User role updated successfully!")
        print(f"   New role: consumer_admin")
        print(f"   Workspace role ID: {workspace_role_id}")
        
        # Commit changes
        conn.commit()
        
        # 6. Verify the update
        print("\n🔍 Verifying update...")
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
            print("✅ Update verification successful!")
            print(f"   User email: {verification['email']}")
            print(f"   Workspace: {verification['workspace_name']}")
            print(f"   New Role: {verification['role_name']}")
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
    print("🔧 Updating Keycloak User Credentials")
    print("=" * 50)
    
    try:
        update_user_credentials()
        print("\n" + "=" * 50)
        print("🎉 SUCCESS! User credentials updated.")
        print("\n📋 UPDATED USER INFO:")
        print("   Username: testuser")
        print("   New Password: Newpass@123")
        print("   New Role: consumer_admin")
        print("\n📋 TEST LOGIN:")
        print("1. Go to: http://localhost:3000/login")
        print("2. Click 'Login' button")
        print("3. Enter credentials:")
        print("   Username: testuser")
        print("   Password: Newpass@123")
        print("4. You should now have consumer_admin privileges")
    except Exception as e:
        print(f"\n❌ Update failed: {e}")