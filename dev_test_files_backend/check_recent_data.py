import asyncio
import logging
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy import select
from models import User, Workspace
from config import settings

async def check():
    db_url = settings.database_url.replace("postgresql://", "postgresql+asyncpg://")
    engine = create_async_engine(db_url)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with async_session() as session:
        print("--- Recent Users ---")
        result = await session.execute(select(User).order_by(User.created_at.desc()).limit(10))
        users = result.scalars().all()
        if not users:
            print("No users found.")
        for u in users:
            print(f"Email: {u.email} | KeycloakID: {u.keycloak_id} | WorkspaceID: {u.workspace_id}")
        
        print("\n--- Recent Workspaces ---")
        result = await session.execute(select(Workspace).order_by(Workspace.created_at.desc()).limit(5))
        workspaces = result.scalars().all()
        for t in workspaces:
            print(f"Name: {t.name} | Slug: {t.slug}")
    
    await engine.dispose()

if __name__ == "__main__":
    asyncio.run(check())
