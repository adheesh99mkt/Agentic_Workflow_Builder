import asyncio
import json
import os
from cryptography.fernet import Fernet
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, text
from backend.database import get_db
from backend.models import Workspace

# Set the encryption key from environment
os.environ['ENCRYPTION_KEY'] = '1lLyxZpEw1ROLxMqoYGjrxUz2f1q56ZAWJcthB0bIxI='

async def decrypt_db_config_properly():
    # Create Fernet cipher
    encryption_key = os.environ.get('ENCRYPTION_KEY')
    if not encryption_key:
        print("ENCRYPTION_KEY not found in environment")
        return
    
    cipher = Fernet(encryption_key.encode())
    
    async for db in get_db():
        try:
            # Get raw data from database
            result = await db.execute(text("SELECT id, name, db_config FROM workspaces LIMIT 1"))
            row = result.fetchone()
            if row:
                workspace_id, name, db_config = row
                print(f'Workspace: {name} (ID: {workspace_id})')
                
                if db_config and "encrypted" in db_config:
                    encrypted_data = db_config["encrypted"]
                    print(f'Encrypted data: {encrypted_data}')
                    print(f'Length: {len(encrypted_data)}')
                    
                    try:
                        # Decrypt the data
                        decrypted_bytes = cipher.decrypt(encrypted_data.encode())
                        json_str = decrypted_bytes.decode()
                        print(f'Decrypted JSON string: {json_str}')
                        
                        # Parse as JSON
                        decrypted_config = json.loads(json_str)
                        print(f'Decrypted DB Config:')
                        for key, value in decrypted_config.items():
                            if key == "password":
                                print(f'  {key}: {"*" * len(str(value))}')
                            else:
                                print(f'  {key}: {value}')
                        print(f'SSL Enabled: {decrypted_config.get("ssl_enabled", False)}')
                        
                        # Now let's test connecting with these credentials
                        print("\n--- Testing Connection ---")
                        test_connection(decrypted_config)
                        
                    except Exception as e:
                        print(f"Error decrypting: {e}")
                else:
                    print("No encrypted db_config found")
            else:
                print("No workspace found")
        except Exception as e:
            print(f"Error: {e}")

def test_connection(config):
    import asyncpg
    import asyncio
    
    async def connect_test():
        try:
            # Test connection with the decrypted config
            conn = await asyncpg.connect(
                host=config['host'],
                port=config['port'],
                database=config['database'],
                user=config['username'],
                password=config['password'],
                ssl=config.get('ssl_enabled', False)
            )
            print("✅ Connection successful!")
            
            # Test a simple query to check date formats
            result = await conn.fetch("SELECT invoice_date FROM icap_invoice LIMIT 3")
            print("Sample invoice dates:")
            for row in result:
                print(f"  {row['invoice_date']}")
            
            await conn.close()
        except Exception as e:
            print(f"❌ Connection failed: {e}")
    
    asyncio.run(connect_test())

if __name__ == "__main__":
    asyncio.run(decrypt_db_config_properly())