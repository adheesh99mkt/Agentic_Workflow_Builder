import asyncio
import asyncpg
import uuid
import time

async def create_test_user():
    # Database connection parameters for Docker PostgreSQL
    host = "localhost"
    port = 5432
    database = "ai_platform_db"
    username = "ai_platform_user"
    password = "ai_platform_password"
    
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
        
        # Create a test workspace with unique slug
        timestamp = int(time.time())
        workspace_id = uuid.uuid4()
        workspace_slug = f"test-workspace-{timestamp}"
        workspace_query = """
        INSERT INTO workspaces (id, name, slug, status, db_type, schema_version, created_at, updated_at)
        VALUES ($1, 'Test Workspace', $2, 'active', 'postgresql', 1, NOW(), NOW())
        ON CONFLICT (id) DO NOTHING
        RETURNING id
        """
        result = await conn.fetchrow(workspace_query, workspace_id, workspace_slug)
        if result:
            print(f"✅ Created workspace: {workspace_id} with slug: {workspace_slug}")
        else:
            print(f"✅ Verified existing workspace: {workspace_id}")
        
        # Create a workspace role using existing master role
        role_id = uuid.uuid4()
        role_query = """
        INSERT INTO workspace_roles (id, workspace_id, master_role_id, is_system_role, created_at, updated_at)
        VALUES ($1, $2, $3, true, NOW(), NOW())
        ON CONFLICT (id) DO NOTHING
        RETURNING id
        """
        # Use the workspace_user master role ID
        master_role_id = '00000000-0000-0000-0000-000000000004'
        result = await conn.fetchrow(role_query, role_id, workspace_id, master_role_id)
        if result:
            print(f"✅ Created workspace role: {role_id}")
        else:
            print(f"✅ Verified existing workspace role: {role_id}")
        
        # Create a test user with the workspace role
        user_id = uuid.uuid4()
        user_query = """
        INSERT INTO users (id, workspace_id, keycloak_id, email, name, workspace_role_id, is_active, email_verified, created_at, updated_at)
        VALUES ($1, $2, $3, 'test@example.com', 'Test User', $4, true, true, NOW(), NOW())
        ON CONFLICT (id) DO NOTHING
        RETURNING id
        """
        result = await conn.fetchrow(user_query, user_id, workspace_id, user_id, role_id)
        if result:
            print(f"✅ Created user: {user_id}")
        else:
            print(f"✅ Verified existing user: {user_id}")
        
        await conn.close()
        print("✅ Test user setup completed successfully")
        print(f"User ID: {user_id}")
        print(f"Workspace ID: {workspace_id}")
        print(f"Role ID: {role_id}")
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    asyncio.run(create_test_user())