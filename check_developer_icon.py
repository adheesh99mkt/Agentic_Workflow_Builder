import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy import select
from models import MenuCategory
from config import settings

async def check_developer_icon():
    engine = create_async_engine(settings.database_url.replace('postgresql://', 'postgresql+asyncpg://'))
    
    async with AsyncSession(engine) as session:
        result = await session.execute(select(MenuCategory).where(MenuCategory.name == 'developer'))
        cat = result.scalars().first()
        print(f'Developer category icon: {cat.icon}')
        await engine.dispose()

if __name__ == "__main__":
    asyncio.run(check_developer_icon())