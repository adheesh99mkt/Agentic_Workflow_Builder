#!/usr/bin/env python3
"""Check specific workspace_user menu items"""

import asyncio
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from config import settings

async def check_workspace_user_menu():
    engine = create_async_engine(settings.database_url.replace('postgresql://', 'postgresql+asyncpg://'))
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with async_session() as session:
        result = await session.execute(text('''
            SELECT mi.name, mi.display_name 
            FROM role_menu_item_mapping rmm 
            JOIN workspace_roles wr ON rmm.workspace_role_id = wr.id 
            JOIN master_roles mr ON wr.master_role_id = mr.id 
            JOIN menu_items mi ON rmm.menu_item_id = mi.id 
            WHERE mr.name = 'workspace_user' AND rmm.is_visible = true 
            ORDER BY mi.name
        '''))
        items = result.fetchall()
        print('workspace_user menu items:')
        for item in items:
            print(f'  - {item[0]} ({item[1]})')

if __name__ == "__main__":
    asyncio.run(check_workspace_user_menu())