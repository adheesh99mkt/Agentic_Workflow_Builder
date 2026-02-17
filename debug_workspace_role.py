#!/usr/bin/env python3
"""Debug the specific workspace role issue"""

import asyncio
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from config import settings

async def debug_workspace_role_issue():
    engine = create_async_engine(settings.database_url.replace('postgresql://', 'postgresql+asyncpg://'))
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with async_session() as session:
        workspace_role_id = '6e8d2136-7a54-427a-97ca-2d3afc683cf6'
        
        print('=== DEBUGGING WORKSPACE ROLE ISSUE ===')
        
        # Check the workspace role details
        result = await session.execute(text('''
            SELECT wr.id, mr.name 
            FROM workspace_roles wr 
            JOIN master_roles mr ON wr.master_role_id = mr.id 
            WHERE wr.id = :wr_id
        '''), {'wr_id': workspace_role_id})
        role = result.fetchone()
        print(f'Workspace role {workspace_role_id}:')
        print(f'  Master role: {role[1] if role else "NOT FOUND"}')
        
        # Check mappings for this specific role
        result2 = await session.execute(text('''
            SELECT COUNT(*) 
            FROM role_menu_item_mapping 
            WHERE workspace_role_id = :wr_id
        '''), {'wr_id': workspace_role_id})
        count = result2.scalar()
        print(f'  Mappings count: {count}')
        
        # Check all consumer_admin workspace roles
        result3 = await session.execute(text('''
            SELECT wr.id, mr.name 
            FROM workspace_roles wr 
            JOIN master_roles mr ON wr.master_role_id = mr.id 
            WHERE mr.name = 'consumer_admin' AND wr.is_system_role = true
        '''))
        roles = result3.fetchall()
        print(f'\nAll consumer_admin workspace roles ({len(roles)} found):')
        for r in roles:
            print(f'  {r[0]} -> {r[1]}')
        
        # Check mappings for each consumer_admin role
        print('\nMappings for each consumer_admin role:')
        for r in roles:
            result4 = await session.execute(text('''
                SELECT COUNT(*) 
                FROM role_menu_item_mapping 
                WHERE workspace_role_id = :wr_id
            '''), {'wr_id': r[0]})
            cnt = result4.scalar()
            print(f'  {r[0]}: {cnt} mappings')

if __name__ == "__main__":
    asyncio.run(debug_workspace_role_issue())