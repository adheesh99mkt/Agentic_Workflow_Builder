import asyncio
from sqlalchemy import text
from database import AsyncSessionLocal
import traceback

async def add_missing_columns():
    try:
        async with AsyncSessionLocal() as session:
            print("Adding missing columns to workspace_schema_versions...")
            
            # Add upload_source
            await session.execute(text("""
                ALTER TABLE workspace_schema_versions 
                ADD COLUMN IF NOT EXISTS upload_source VARCHAR(255);
            """))
            
            # Add validation_status
            await session.execute(text("""
                ALTER TABLE workspace_schema_versions 
                ADD COLUMN IF NOT EXISTS validation_status VARCHAR(50) DEFAULT 'pending' NOT NULL;
            """))
            
            # Add validation_errors
            await session.execute(text("""
                ALTER TABLE workspace_schema_versions 
                ADD COLUMN IF NOT EXISTS validation_errors JSONB;
            """))
            
            await session.commit()
            print("Done successfully.")

    except Exception as e:
        traceback.print_exc()
        print(f"ERROR: {e}")

if __name__ == "__main__":
    asyncio.run(add_missing_columns())
