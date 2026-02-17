"""
Run database migrations
"""

import asyncio
import asyncpg
import os
from pathlib import Path

async def run_migration():
    """Run the schema versions migration"""
    
    # Database connection
    db_url = os.getenv("DATABASE_URL", "postgresql://platform_admin:changeme123@localhost:5432/ai_platform")
    
    # Read migration file
    migration_file = Path(__file__).parent.parent / "database" / "migrations" / "002_add_sessions_and_schema_versions.sql"
    
    with open(migration_file, 'r') as f:
        migration_sql = f.read()
    
    # Connect and execute
    conn = await asyncpg.connect(db_url)
    
    try:
        print("Running migration: 002_add_sessions_and_schema_versions.sql")
        await conn.execute(migration_sql)
        print("✅ Migration completed successfully!")
        
        # Verify tables were created
        tables = await conn.fetch("""
            SELECT tablename FROM pg_tables 
            WHERE schemaname = 'public' 
            AND tablename IN ('agent_sessions', 'workspace_schema_versions')
            ORDER BY tablename
        """)
        
        print("\n✅ Tables created:")
        for table in tables:
            print(f"  - {table['tablename']}")
            
    except Exception as e:
        print(f"❌ Migration failed: {e}")
        raise
    finally:
        await conn.close()

if __name__ == "__main__":
    asyncio.run(run_migration())
