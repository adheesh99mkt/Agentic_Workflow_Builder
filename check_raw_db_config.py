import asyncio
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, text
from backend.database import get_db
from backend.models import Workspace

async def check_raw_db_config():
    async for db in get_db():
        try:
            # Get raw data from database
            result = await db.execute(text("SELECT id, name, db_config FROM workspaces LIMIT 1"))
            row = result.fetchone()
            if row:
                workspace_id, name, db_config = row
                print(f'Workspace: {name} (ID: {workspace_id})')
                print(f'Raw db_config: {db_config}')
                print(f'Type: {type(db_config)}')
                
                if db_config and "encrypted" in db_config:
                    encrypted_data = db_config["encrypted"]
                    print(f'Encrypted data: {encrypted_data}')
                    print(f'Length: {len(encrypted_data)}')
                else:
                    print("No encrypted db_config found")
            else:
                print("No workspace found")
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(check_raw_db_config())