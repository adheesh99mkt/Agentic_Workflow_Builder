#!/usr/bin/env python3
"""Check all menu item names"""

import asyncio
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from config import settings

async def check_menu_item_names():
    engine = create_async_engine(settings.database_url.replace('postgresql://', 'postgresql+asyncpg://'))
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with async_session() as session:
        result = await session.execute(text('SELECT name, display_name FROM menu_items'))
        items = result.fetchall()
        print('All menu items:')
        for item in items:
            print(f'  {item[0]} -> {item[1]}')

if __name__ == "__main__":
    asyncio.run(check_menu_item_names())