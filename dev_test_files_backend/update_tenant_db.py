
import asyncio
from sqlalchemy import select
from database import AsyncSessionLocal
from models import Workspace
from services.encryption import encrypt_credentials

async def update_workspace_db():
    async with AsyncSessionLocal() as session:
        # Get the first workspace
        stmt = select(Workspace).limit(1)
        result = await session.execute(stmt)
        workspace = result.scalar_one_or_none()
        
        if not workspace:
            print("No workspace found to update")
            return
            
        print(f"Updating workspace: {workspace.slug} ({workspace.id})")
        
        creds = {
            "host": "icap-dev.cluster-cxrk1hzfixim.us-east-1.rds.amazonaws.com",
            "port": 5432,
            "database": "icap_dev",
            "username": "postgres",
            "password": "Icap#1234",
            "ssl_enabled": True # Force SSL Enabled
        }
        
        workspace.db_config = {"encrypted": encrypt_credentials(creds)}
        await session.commit()
        print("Workspace database configuration updated successfully (SSL Enabled: True)")

if __name__ == "__main__":
    asyncio.run(update_workspace_db())
