#!/usr/bin/env python3
"""Check specific role mappings for the user's workspace role"""

import asyncio
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from config import settings

async def check_specific_role_mappings():
    engine = create_async_engine(settings.database_url.replace('postgresql://', 'postgresql+asyncpg://'))
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with async_session() as session:
        # Check the specific workspace role
        workspace_role_id = '6e8d2136-7a54-427a-97ca-2d3afc683cf6'
        
        print(f'Checking workspace role: {workspace_role_id}')
        
        # Get master role for this workspace role
        result = await session.execute(text('''
            SELECT wr.id, mr.name 
            FROM workspace_roles wr 
            JOIN master_roles mr ON wr.master_role_id = mr.id 
            WHERE wr.id = :wr_id
        '''), {'wr_id': workspace_role_id})
        role = result.fetchone()
        
        print(f'Master role: {role[1] if role else "NOT FOUND"}')
        
        # Count mappings for this workspace role
        result2 = await session.execute(text('''
            SELECT COUNT(*) 
            FROM role_menu_item_mapping 
            WHERE workspace_role_id = :wr_id AND is_visible = true
        '''), {'wr_id': workspace_role_id})
        count = result2.scalar()
        print(f'Mappings for this workspace role: {count}')
        
        # Check if there are ANY mappings for consumer_admin master role
        result3 = await session.execute(text('''
            SELECT COUNT(*) 
            FROM role_menu_item_mapping rmm
            JOIN workspace_roles wr ON rmm.workspace_role_id = wr.id
            JOIN master_roles mr ON wr.master_role_id = mr.id
            WHERE mr.name = 'consumer_admin' AND rmm.is_visible = true
        '''))
        consumer_admin_count = result3.scalar()
        print(f'Total consumer_admin mappings: {consumer_admin_count}')

if __name__ == "__main__":
    asyncio.run(check_specific_role_mappings())