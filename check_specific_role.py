#!/usr/bin/env python3
"""Check specific workspace role mappings"""

import asyncio
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from config import settings

async def check_workspace_role():
    engine = create_async_engine(settings.database_url.replace('postgresql://', 'postgresql+asyncpg://'))
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with async_session() as session:
        workspace_role_id = '6e8d2136-7a54-427a-97ca-2d3afc683cf6'
        
        # Count mappings
        result = await session.execute(text('''
            SELECT COUNT(*) 
            FROM role_menu_item_mapping 
            WHERE workspace_role_id = :wr_id
        '''), {'wr_id': workspace_role_id})
        count = result.scalar()
        print(f'Mappings for workspace role {workspace_role_id}: {count}')
        
        # List menu items
        result2 = await session.execute(text('''
            SELECT mi.name 
            FROM role_menu_item_mapping rmm 
            JOIN menu_items mi ON rmm.menu_item_id = mi.id 
            WHERE rmm.workspace_role_id = :wr_id
        '''), {'wr_id': workspace_role_id})
        items = result2.fetchall()
        print('Menu items:')
        for item in items:
            print(f'  - {item[0]}')

if __name__ == "__main__":
    asyncio.run(check_workspace_role())