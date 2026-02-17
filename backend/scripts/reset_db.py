"""
Script to reset the database and re-seed with new permissions structure.
"""

import asyncio
from sqlalchemy import text
from database import engine, AsyncSessionLocal
from seed import seed_db

async def reset_database():
    """Drop all tables and recreate schema"""
    async with engine.begin() as conn:
        await conn.execute(text("DROP SCHEMA public CASCADE"))
        await conn.execute(text("CREATE SCHEMA public"))
    
    print("Database reset complete. Seeding with new permissions...")
    await seed_db()

if __name__ == "__main__":
    asyncio.run(reset_database())