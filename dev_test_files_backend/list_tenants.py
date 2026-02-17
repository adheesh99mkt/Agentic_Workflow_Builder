import asyncio
from sqlalchemy import text
from database import AsyncSessionLocal

async def list_data():
    try:
        async with AsyncSessionLocal() as session:
            print("\n--- WORKSPACES (Raw SQL) ---")
            result = await session.execute(text("SELECT id, slug FROM public.workspaces"))
            rows = result.fetchall()
            print(f"Count: {len(rows)}")
            for row in rows:
                print(f"UUID: {row[0]} -- Slug: {row[1]}")
            
            print("\n--- USERS (Raw SQL) ---")
            result_u = await session.execute(text("SELECT id, email, workspace_id FROM public.users"))
            rows_u = result_u.fetchall()
            print(f"Count: {len(rows_u)}")
            for row in rows_u:
                print(f"ID: {row[0]} -- Email: {row[1]} -- WorkspaceID: {row[2]}")
    except Exception as e:
        print(f"ERROR: {e}")

if __name__ == "__main__":
    asyncio.run(list_data())
