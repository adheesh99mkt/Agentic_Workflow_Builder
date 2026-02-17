import asyncio
import logging
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy import select
from models import User
from config import settings

async def check():
    db_url = settings.database_url.replace("postgresql://", "postgresql+asyncpg://")
    engine = create_async_engine(db_url)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with async_session() as session:
        print("--- FULL USER LIST (LAST 10) ---")
        result = await session.execute(select(User).order_by(User.created_at.desc()).limit(10))
        for u in result.scalars().all():
            print(f"ID: {u.id}")
            print(f"Email: {u.email}")
            print(f"KC_ID: {u.keycloak_id}")
            print(f"Workspace: {u.workspace_id}")
            print("-" * 20)
    
    await engine.dispose()

if __name__ == "__main__":
    asyncio.run(check())
