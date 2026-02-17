#!/usr/bin/env python3
"""
Simple migration script to create menu tables and seed initial data.
Run this from the project root directory.
"""

import sys
import os

# Add the project root to Python path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

print(f"Project root: {project_root}")
print(f"Python path: {sys.path[:3]}")

try:
    # Import required modules
    from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
    from config import settings
    from models import Base
    from seed_menu import seed_menu_system
    
    import asyncio
    
    async def create_menu_tables():
        """Create the menu-related tables in the database."""
        print("Creating menu tables...")
        engine = create_async_engine(settings.database_url, echo=True)
        
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
            print("✅ Menu tables created successfully!")
        return engine
    
    async def main():
        """Main migration function."""
        try:
            # Create tables
            engine = await create_menu_tables()
            
            # Seed data
            async with AsyncSession(engine) as db:
                try:
                    await seed_menu_system(db)
                    print("✅ Menu system seeded successfully!")
                except Exception as e:
                    print(f"❌ Error seeding menu system: {e}")
                    await db.rollback()
                finally:
                    await db.close()
        
        except Exception as e:
            print(f"❌ Migration failed: {e}")
            import traceback
            traceback.print_exc()
        finally:
            await engine.dispose()
    
    if __name__ == "__main__":
        print("Starting menu migration...")
        asyncio.run(main())
        print("Migration completed!")
        
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("Make sure you're running this from the project root directory:")
    print(f"cd {project_root}")
    print("python run_menu_migration.py")
except Exception as e:
    print(f"❌ Unexpected error: {e}")
    import traceback
    traceback.print_exc()