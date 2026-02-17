#!/usr/bin/env python3
"""Diagnostic script to check menu system status"""

import asyncio
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from config import settings

async def diagnose_menu_issue():
    engine = create_async_engine(settings.database_url.replace("postgresql://", "postgresql+asyncpg://"))
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with async_session() as session:
        print('=== MENU SYSTEM DIAGNOSTIC ===')
        
        # Check menu items
        try:
            menu_items = await session.execute(text('SELECT COUNT(*) FROM menu_items'))
            menu_count = menu_items.scalar()
            print(f'Menu items count: {menu_count}')
        except Exception as e:
            print(f'Error checking menu_items: {e}')
            menu_count = 0
        
        # Check role mappings
        try:
            mappings = await session.execute(text('SELECT COUNT(*) FROM role_menu_item_mapping'))
            mapping_count = mappings.scalar()
            print(f'Role mappings count: {mapping_count}')
        except Exception as e:
            print(f'Error checking role_menu_item_mapping: {e}')
            mapping_count = 0
        
        # Check workspace roles
        try:
            ws_roles = await session.execute(text('SELECT COUNT(*) FROM workspace_roles'))
            ws_role_count = ws_roles.scalar()
            print(f'Workspace roles count: {ws_role_count}')
        except Exception as e:
            print(f'Error checking workspace_roles: {e}')
            ws_role_count = 0
        
        # Check master roles
        try:
            master_roles = await session.execute(text('SELECT COUNT(*) FROM master_roles'))
            master_role_count = master_roles.scalar()
            print(f'Master roles count: {master_role_count}')
        except Exception as e:
            print(f'Error checking master_roles: {e}')
            master_role_count = 0
            
        if menu_count > 0 and mapping_count > 0 and master_role_count > 0:
            # Show sample mappings
            print('\nSample role mappings:')
            try:
                sample = await session.execute(text('''
                    SELECT 
                        mr.name as role_name,
                        mi.name as menu_item,
                        rmm.is_visible
                    FROM role_menu_item_mapping rmm
                    JOIN workspace_roles wr ON rmm.workspace_role_id = wr.id
                    JOIN master_roles mr ON wr.master_role_id = mr.id
                    JOIN menu_items mi ON rmm.menu_item_id = mi.id
                    LIMIT 10
                '''))
                for row in sample.fetchall():
                    print(f'  {row[0]} -> {row[1]} (visible: {row[2]})')
            except Exception as e:
                print(f'Error fetching sample mappings: {e}')
                
            # Check specific role mappings for workspace_user
            print('\nChecking workspace_user mappings:')
            try:
                ws_user_mappings = await session.execute(text('''
                    SELECT 
                        mr.name as role_name,
                        COUNT(mi.id) as menu_item_count
                    FROM role_menu_item_mapping rmm
                    JOIN workspace_roles wr ON rmm.workspace_role_id = wr.id
                    JOIN master_roles mr ON wr.master_role_id = mr.id
                    JOIN menu_items mi ON rmm.menu_item_id = mi.id
                    WHERE mr.name = 'workspace_user' AND rmm.is_visible = true
                    GROUP BY mr.name
                '''))
                ws_user_result = ws_user_mappings.fetchone()
                if ws_user_result:
                    print(f'  workspace_user has {ws_user_result[1]} visible menu items')
                else:
                    print('  No mappings found for workspace_user')
            except Exception as e:
                print(f'Error checking workspace_user mappings: {e}')
                
        else:
            print('Missing required data - run seed_menu.py')
            if menu_count == 0:
                print('- No menu items found')
            if mapping_count == 0:
                print('- No role mappings found')
            if master_role_count == 0:
                print('- No master roles found')

if __name__ == "__main__":
    asyncio.run(diagnose_menu_issue())