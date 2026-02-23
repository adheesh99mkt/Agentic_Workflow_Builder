import asyncio
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from backend.database import get_db
from backend.models import Workspace

async def check_all_workspaces():
    async for db in get_db():
        try:
            result = await db.execute(select(Workspace))
            workspaces = result.scalars().all()
            
            print(f"Found {len(workspaces)} workspaces:")
            for w in workspaces:
                print(f"\nWorkspace: {w.name} (ID: {w.id})")
                print(f"  Slug: {w.slug}")
                print(f"  DB Type: {w.db_type}")
                print(f"  DB Config: {w.db_config}")
                if w.db_config and "encrypted" in w.db_config:
                    print(f"  Encrypted config present: Yes")
                else:
                    print(f"  Encrypted config present: No")
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(check_all_workspaces())