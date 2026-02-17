import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy import select
from models import User
from config import settings
import sys

async def check(email):
    db_url = settings.database_url.replace("postgresql://", "postgresql+asyncpg://")
    engine = create_async_engine(db_url)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with async_session() as session:
        res = await session.execute(select(User).where(User.email == email))
        u = res.scalar_one_or_none()
        if u:
            print(f"FOUND: {u.email}")
            print(f"KC_ID: {u.keycloak_id}")
            print(f"WORKSPACE: {u.workspace_id}")
        else:
            print(f"NOT FOUND: {email}")
    await engine.dispose()

if __name__ == "__main__":
    email = sys.argv[1] if len(sys.argv) > 1 else "jopevel827@icubik.com"
    asyncio.run(check(email))
