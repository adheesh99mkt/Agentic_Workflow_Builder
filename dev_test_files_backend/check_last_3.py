import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy import select
from models import User
from config import settings

async def check():
    db_url = settings.database_url.replace("postgresql://", "postgresql+asyncpg://")
    engine = create_async_engine(db_url)
    async_session = sessionmaker(engine, class_=AsyncSession)
    async with async_session() as s:
        res = await s.execute(select(User).order_by(User.created_at.desc()).limit(3))
        for u in res.scalars().all():
            print(f"EMAIL: {u.email}")
            print(f"KC_ID: {u.keycloak_id}")
            print(f"ROLE: {u.role}")
            print(f"WORKSPACE: {u.workspace_id}")
            print("-" * 10)
    await engine.dispose()

if __name__ == "__main__":
    asyncio.run(check())
