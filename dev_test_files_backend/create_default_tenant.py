import asyncio
from sqlalchemy import text
from database import AsyncSessionLocal
import traceback

async def create_default():
    WORKSPACE_ID = "00000000-0000-0000-0000-000000000001"
    USER_ID = "00000000-0000-0000-0000-000000000001"
    
    try:
        async with AsyncSessionLocal() as session:
            print("Checking workspace...")
            res = await session.execute(text(f"SELECT id FROM public.workspaces WHERE id = '{WORKSPACE_ID}'"))
            if not res.scalar():
                print("Creating workspace (Raw SQL)...")
                # Note: db_type enum might be 'postgresql' or 'POSTGRESQL' depending on how it was created
                # Try 'postgresql' which matches the Python Enum value string
                await session.execute(text(f"""
                    INSERT INTO public.workspaces (id, name, slug, status, db_type, db_config, schema_metadata, schema_version, created_at, updated_at)
                    VALUES ('{WORKSPACE_ID}', 'Default Workspace', 'default', 'active', 'postgresql', '{{}}', '{{"tables": []}}', 1, NOW(), NOW())
                """))
            else:
                print("Workspace exists.")
                
            print("Checking user...")
            res_u = await session.execute(text(f"SELECT id FROM public.users WHERE id = '{USER_ID}'"))
            if not res_u.scalar():
                print("Creating user (Raw SQL)...")
                await session.execute(text(f"""
                    INSERT INTO public.users (id, email, keycloak_id, workspace_id, role, is_active, created_at, updated_at)
                    VALUES ('{USER_ID}', 'admin@example.com', '{USER_ID}', '{WORKSPACE_ID}', 'workspace_admin', true, NOW(), NOW())
                """))
            else:
                print("User exists.")
                
            await session.commit()
            print("Done successfully.")

    except Exception as e:
        traceback.print_exc()
        print(f"ERROR: {e}")

if __name__ == "__main__":
    asyncio.run(create_default())
