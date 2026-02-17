#!/usr/bin/env python3
"""
Migration script to create menu tables and seed initial data.
Run this to set up the database-driven menu system.
"""

import sys
import os
import asyncio

# Add the project root to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy import create_engine, text
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from config import settings
from models import Base
from seed_menu import seed_menu_system


async def create_menu_tables():
    """Create the menu-related tables in the database."""
    # Create async engine
    engine = create_async_engine(settings.database_url, echo=True)
    
    async with engine.begin() as conn:
        # Create all tables
        await conn.run_sync(Base.metadata.create_all)
        print("Menu tables created successfully!")


async def main():
    """Main migration function."""
    try:
        # Create tables
        await create_menu_tables()
        
        # Seed data
        engine = create_async_engine(settings.database_url)
        async with AsyncSession(engine) as db:
            try:
                await seed_menu_system(db)
                print("Menu system seeded successfully!")
            except Exception as e:
                print(f"Error seeding menu system: {e}")
                await db.rollback()
            finally:
                await db.close()
    
    except Exception as e:
        print(f"Migration failed: {e}")
    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
