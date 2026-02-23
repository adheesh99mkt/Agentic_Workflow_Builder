import asyncio
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from backend.database import get_db
from backend.models import Workspace
from backend.services.developer.encryption import decrypt_credentials

async def check_decrypted_db_config():
    async for db in get_db():
        try:
            result = await db.execute(select(Workspace))
            workspaces = result.scalars().all()
            for w in workspaces:
                print(f'Workspace: {w.name}')
                if w.db_config and "encrypted" in w.db_config:
                    try:
                        creds = decrypt_credentials(w.db_config["encrypted"])
                        print(f'Decrypted DB Config:')
                        for key, value in creds.items():
                            if key == "password":
                                print(f'  {key}: {"*" * len(str(value))}')
                            else:
                                print(f'  {key}: {value}')
                        print(f'SSL Enabled: {creds.get("ssl_enabled", False)}')
                        break
                    except Exception as e:
                        print(f"Error decrypting: {e}")
                else:
                    print("No encrypted db_config found")
                break
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(check_decrypted_db_config())