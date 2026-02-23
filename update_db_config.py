import asyncio
import os
from cryptography.fernet import Fernet
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from backend.database import get_db
from backend.models import Workspace
from backend.services.developer.encryption import encrypt_credentials

# Set the encryption key from environment
os.environ['ENCRYPTION_KEY'] = '1lLyxZpEw1ROLxMqoYGjrxUz2f1q56ZAWJcthB0bIxI='

async def update_platform_db_config():
    # Database configuration from .env
    db_config = {
        "host": "icap-dev.cluster-cxrk1hzfixim.us-east-1.rds.amazonaws.com",
        "port": 5432,
        "database": "icap_dev",
        "username": "postgres",
        "password": "Icap#1234",
        "ssl_enabled": False  # Based on what we found in the decrypted config
    }
    
    print("New database configuration:")
    for key, value in db_config.items():
        if key == "password":
            print(f"  {key}: {'*' * len(value)}")
        else:
            print(f"  {key}: {value}")
    
    async for db in get_db():
        try:
            # Find the Platform workspace
            stmt = select(Workspace).where(Workspace.slug == "platform")
            result = await db.execute(stmt)
            workspace = result.scalar_one_or_none()
            
            if not workspace:
                print("❌ Platform workspace not found")
                return
            
            print(f"Found workspace: {workspace.name} (ID: {workspace.id})")
            print(f"Current db_config: {workspace.db_config}")
            
            # Encrypt the new configuration
            encrypted_config = encrypt_credentials(db_config)
            print(f"Encrypted config length: {len(encrypted_config)}")
            
            # Update the workspace
            workspace.db_config = {"encrypted": encrypted_config}
            
            await db.commit()
            print("✅ Platform workspace database configuration updated successfully!")
            
            # Verify the update
            await db.refresh(workspace)
            print(f"Updated db_config: {workspace.db_config}")
            
        except Exception as e:
            print(f"❌ Error updating database configuration: {e}")
            await db.rollback()

if __name__ == "__main__":
    asyncio.run(update_platform_db_config())