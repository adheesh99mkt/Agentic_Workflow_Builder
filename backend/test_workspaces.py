import asyncio
from database import engine
from models import Workspace
from sqlalchemy import select

async def test_workspaces():
    async with engine.connect() as conn:
        result = await conn.execute(select(Workspace))
        workspaces = result.fetchall()
        print(f'Found {len(workspaces)} workspaces:')
        for ws in workspaces:
            print(f'  - {ws.name} ({ws.id}) - Status: {ws.status}')

if __name__ == "__main__":
    asyncio.run(test_workspaces())