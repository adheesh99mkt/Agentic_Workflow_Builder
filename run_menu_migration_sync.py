#!/usr/bin/env python3
"""
Simple migration script to create menu tables and seed initial data.
Uses sync engine to avoid async driver issues.
Run this from the project root directory.
"""

import sys
import os

# Add the project root to Python path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

print(f"Project root: {project_root}")

try:
    # Import required modules
    from sqlalchemy import create_engine, text
    from sqlalchemy.orm import sessionmaker
    from config import settings
    from models import Base
    from seed_menu import seed_menu_system
    
    import asyncio
    
    def create_menu_tables():
        """Create the menu-related tables in the database."""
        print("Creating menu tables...")
        # Use sync engine with psycopg2
        engine = create_engine(settings.database_url, echo=True)
        
        # Create all tables
        Base.metadata.create_all(bind=engine)
        print("✅ Menu tables created successfully!")
        return engine
    
    def main():
        """Main migration function."""
        try:
            # Create tables
            engine = create_menu_tables()
            
            # Create session
            Session = sessionmaker(bind=engine)
            session = Session()
            
            try:
                # Run async seed function in event loop
                asyncio.run(seed_menu_system(session))
                print("✅ Menu system seeded successfully!")
            except Exception as e:
                print(f"❌ Error seeding menu system: {e}")
                session.rollback()
            finally:
                session.close()
        
        except Exception as e:
            print(f"❌ Migration failed: {e}")
            import traceback
            traceback.print_exc()
        finally:
            engine.dispose()
    
    if __name__ == "__main__":
        print("Starting menu migration...")
        main()
        print("Migration completed!")
        
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("Make sure you're running this from the project root directory:")
    print(f"cd {project_root}")
    print("python run_menu_migration_sync.py")
except Exception as e:
    print(f"❌ Unexpected error: {e}")
    import traceback
    traceback.print_exc()