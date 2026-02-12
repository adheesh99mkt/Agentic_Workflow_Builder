import asyncio
from sqlalchemy import select
from database import get_db, engine
from models import Tenant, User

async def list_data():
    async with get_db() as session:
        # Tenants
        result = await session.execute(select(Tenant))
        tenants = result.scalars().all()
        print(f"Tenants: {len(tenants)}")
        for t in tenants:
            print(f"ID: {t.id} | Slug: {t.slug}")
        
        # Checking Users
        result_u = await session.execute(select(User))
        users = result_u.scalars().all()
        print(f"Users: {len(tenants)}")
        for u in users:
            print(f"ID: {u.id} | Email: {u.email} | TenantID: {u.tenant_id}")

if __name__ == "__main__":
    asyncio.run(list_data())
