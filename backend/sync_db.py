
import asyncio
from sqlalchemy import text
from database import engine, init_db

async def sync_schema():
    print("Syncing database schema...")
    
    # Run init_db to create any missing tables (like 'roles')
    await init_db()
    
    async with engine.begin() as conn:
        # Check if custom_role_id exists in users table
        try:
            await conn.execute(text("ALTER TABLE users ADD COLUMN custom_role_id UUID REFERENCES roles(id) ON DELETE SET NULL"))
            print("Added custom_role_id to users table.")
        except Exception as e:
            if "already exists" in str(e).lower():
                print("Column custom_role_id already exists.")
            else:
                print(f"Error adding column: {e}")

    print("Schema sync complete.")

if __name__ == "__main__":
    asyncio.run(sync_schema())
