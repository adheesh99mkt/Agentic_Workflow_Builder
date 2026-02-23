import asyncio
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from backend.database import get_db
from backend.models import Workspace

async def check_db_config():
    async for db in get_db():
        try:
            result = await db.execute(select(Workspace))
            workspaces = result.scalars().all()
            for w in workspaces:
                print(f'Workspace: {w.name}')
                print(f'DB Config: {w.db_config}')
                break
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(check_db_config())