import asyncio
import os
from cryptography.fernet import Fernet
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from backend.database import get_db
from backend.models import Workspace

# Set the encryption key from environment
os.environ['ENCRYPTION_KEY'] = '1lLyxZpEw1ROLxMqoYGjrxUz2f1q56ZAWJcthB0bIxI='

async def decrypt_and_check_db_config():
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
            for w in workspaces:
                print(f'Workspace: {w.name}')
                if w.db_config and "encrypted" in w.db_config:
                    try:
                        # Decrypt the encrypted config
                        encrypted_data = w.db_config["encrypted"]
                        decrypted_bytes = cipher.decrypt(encrypted_data.encode())
                        decrypted_config = eval(decrypted_bytes.decode())  # This is a dict
                        
                        print(f'Decrypted DB Config:')
                        for key, value in decrypted_config.items():
                            if key == "password":
                                print(f'  {key}: {"*" * len(str(value))}')
                            else:
                                print(f'  {key}: {value}')
                        print(f'SSL Enabled: {decrypted_config.get("ssl_enabled", False)}')
                        break
                    except Exception as e:
                        print(f"Error decrypting: {e}")
                        print(f"Encrypted data length: {len(w.db_config['encrypted'])}")
                else:
                    print("No encrypted db_config found")
                break
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(decrypt_and_check_db_config())