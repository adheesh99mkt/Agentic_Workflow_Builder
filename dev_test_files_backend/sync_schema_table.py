import asyncio
from sqlalchemy import text
from database import AsyncSessionLocal
import traceback

async def sync_schema_versions_table():
    try:
        async with AsyncSessionLocal() as session:
            print("Syncing workspace_schema_versions table columns...")
            
            # List of columns to ensure exist based on the model
            columns_to_add = [
                ("upload_source", "VARCHAR(255)"),
                ("validation_status", "VARCHAR(50) DEFAULT 'pending' NOT NULL"),
                ("validation_errors", "JSONB"),
                ("created_at", "TIMESTAMP WITH TIME ZONE DEFAULT NOW()"),
                ("is_active", "BOOLEAN DEFAULT TRUE NOT NULL")
            ]
            
            for col_name, col_type in columns_to_add:
                print(f"Adding column {col_name} if not exists...")
                try:
                    await session.execute(text(f"ALTER TABLE workspace_schema_versions ADD COLUMN IF NOT EXISTS {col_name} {col_type};"))
                except Exception as e:
                    print(f"Error adding {col_name}: {e}")
            
            await session.commit()
            print("Done successfully.")

    except Exception as e:
        traceback.print_exc()
        print(f"ERROR: {e}")

if __name__ == "__main__":
    asyncio.run(sync_schema_versions_table())
