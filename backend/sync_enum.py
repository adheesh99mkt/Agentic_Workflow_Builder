
import asyncio
from sqlalchemy import text
from database import engine

async def sync_enum():
    async with engine.begin() as conn:
        try:
            # PostgreSQL command to add value to existing enum
            # We wrap in try block because it will fail if the value already exists
            await conn.execute(text("ALTER TYPE user_role_enum ADD VALUE IF NOT EXISTS 'custom'"))
            print("Added 'custom' to user_role_enum.")
        except Exception as e:
            print(f"Note: Could not add 'custom' to enum (might already exist or type not found): {e}")

if __name__ == "__main__":
    asyncio.run(sync_enum())
