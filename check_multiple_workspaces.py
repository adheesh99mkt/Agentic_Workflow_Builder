import asyncio
import json
import os
from cryptography.fernet import Fernet
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from backend.database import get_db
from backend.models import Workspace

# Set the encryption key from environment
os.environ['ENCRYPTION_KEY'] = '1lLyxZpEw1ROLxMqoYGjrxUz2f1q56ZAWJcthB0bIxI='

async def decrypt_multiple_workspaces():
    # Create Fernet cipher
    encryption_key = os.environ.get('ENCRYPTION_KEY')
    if not encryption_key:
        print("ENCRYPTION_KEY not found in environment")
        return
    
    cipher = Fernet(encryption_key.encode())
    
    async for db in get_db():
        try:
            result = await db.execute(select(Workspace))
            workspaces = result.scalars().all()
            
            print(f"Checking {len(workspaces)} workspaces for valid DB configs:")
            
            valid_configs = 0
            for i, w in enumerate(workspaces[:10]):  # Check first 10 workspaces
                if w.db_config and "encrypted" in w.db_config:
                    try:
                        encrypted_data = w.db_config["encrypted"]
                        decrypted_bytes = cipher.decrypt(encrypted_data.encode())
                        json_str = decrypted_bytes.decode()
                        decrypted_config = json.loads(json_str)
                        
                        if decrypted_config and len(decrypted_config) > 0:
                            print(f"  ✅ {w.name} ({w.slug}): {len(decrypted_config)} config items")
                            valid_configs += 1
                            if valid_configs <= 3:  # Show details for first 3 valid configs
                                print(f"    Config: {decrypted_config}")
                        else:
                            print(f"  ❌ {w.name} ({w.slug}): Empty config")
                    except Exception as e:
                        print(f"  ❌ {w.name} ({w.slug}): Decryption error - {str(e)[:50]}")
                else:
                    print(f"  ❌ {w.name} ({w.slug}): No encrypted config")
            
            print(f"\nFound {valid_configs} workspaces with valid database configurations")
            
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(decrypt_multiple_workspaces())