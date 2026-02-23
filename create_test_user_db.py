import asyncio
import asyncpg
import uuid

async def create_test_user():
    # Database connection parameters from .env
    host = "icap-dev.cluster-cxrk1hzfixim.us-east-1.rds.amazonaws.com"
    port = 5432
    database = "postgres"
    username = "postgres"
    password = "Icap#1234"
    
    try:
        # Connect to the database
        conn = await asyncpg.connect(
            host=host,
            port=port,
            database=database,
            user=username,
            password=password
        )
        
        print("✅ Connected to database")
        
        # Create a test workspace first
        workspace_id = uuid.uuid4()
        workspace_query = """
        INSERT INTO workspaces (id, name, slug, status, db_type, schema_version, created_at, updated_at)
        VALUES ($1, 'Test Workspace', 'test-workspace', 'active', 'postgresql', 1, NOW(), NOW())
        ON CONFLICT (id) DO NOTHING
        """
        await conn.execute(workspace_query, workspace_id)
        print(f"✅ Created/verified workspace: {workspace_id}")
        
        # Create a test user
        user_id = uuid.uuid4()
        user_query = """
        INSERT INTO users (id, workspace_id, keycloak_id, email, name, is_active, email_verified, created_at, updated_at)
        VALUES ($1, $2, $3, 'test@example.com', 'Test User', true, true, NOW(), NOW())
        ON CONFLICT (id) DO NOTHING
        """
        await conn.execute(user_query, user_id, workspace_id, user_id)
        print(f"✅ Created/verified user: {user_id}")
        
        # Create a workspace role
        role_id = uuid.uuid4()
        role_query = """
        INSERT INTO workspace_roles (id, workspace_id, master_role_id, is_system_role, created_at, updated_at)
        VALUES ($1, $2, $3, true, NOW(), NOW())
        ON CONFLICT (id) DO NOTHING
        """
        # Use a default master role ID (this should exist in the database)
        master_role_id = '11111111-1111-1111-1111-111111111111'
        await conn.execute(role_query, role_id, workspace_id, master_role_id)
        print(f"✅ Created/verified workspace role: {role_id}")
        
        # Update the user with the workspace role
        update_user_query = """
        UPDATE users 
        SET workspace_role_id = $1 
        WHERE id = $2
        """
        await conn.execute(update_user_query, role_id, user_id)
        print("✅ Updated user with workspace role")
        
        await conn.close()
        print("✅ Test user setup completed successfully")
        print(f"User ID: {user_id}")
        print(f"Workspace ID: {workspace_id}")
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    asyncio.run(create_test_user())