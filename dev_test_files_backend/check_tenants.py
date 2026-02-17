
import asyncio
from sqlalchemy import select
from database import AsyncSessionLocal
from models import Workspace
from services.encryption import decrypt_credentials
import json

async def check_workspaces():
    async with AsyncSessionLocal() as session:
        stmt = select(Workspace)
        result = await session.execute(stmt)
        workspaces = result.scalars().all()
        
        print(f"DEBUG_START")
        print(f"COUNT:{len(workspaces)}")
        for t in workspaces:
            print(f"WORKSPACE:{t.slug}")
            if t.db_config and "encrypted" in t.db_config:
                try:
                    creds = decrypt_credentials(t.db_config["encrypted"])
                    print(f"CONFIG:{json.dumps({k:v for k,v in creds.items() if k != 'password'})}")
                    print(f"SSL:{creds.get('ssl_enabled')}")
                except Exception as e:
                    print(f"ERROR:Decrypt failed: {e}")
            else:
                print("CONFIG:EMPTY")
        print(f"DEBUG_END")

if __name__ == "__main__":
    asyncio.run(check_workspaces())
