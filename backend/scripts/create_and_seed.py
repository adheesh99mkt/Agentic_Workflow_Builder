"""
Script to create database tables and seed with new permissions structure.
"""

import asyncio
from database import engine, AsyncSessionLocal, Base
from seed import seed_db

async def create_and_seed():
    """Create tables and seed data"""
    # Create all tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    print("Database tables created. Seeding with new permissions...")
    await seed_db()

if __name__ == "__main__":
    asyncio.run(create_and_seed())