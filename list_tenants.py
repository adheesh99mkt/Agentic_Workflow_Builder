import asyncio
from sqlalchemy import select
from database import get_db, engine
from models import Workspace, WorkspaceUser

async def list_data():
    async with get_db() as session:
        # Workspaces
        result = await session.execute(select(Workspace))
        workspaces = result.scalars().all()
        print(f"Workspaces: {len(workspaces)}")
        for t in workspaces:
            print(f"ID: {t.id} | Slug: {t.slug}")
        
        # Checking Users
        result_u = await session.execute(select(User))
        users = result_u.scalars().all()
        print(f"Users: {len(workspaces)}")
        for u in users:
            print(f"ID: {u.id} | Email: {u.email} | WorkspaceID: {u.workspace_id}")

if __name__ == "__main__":
    asyncio.run(list_data())
