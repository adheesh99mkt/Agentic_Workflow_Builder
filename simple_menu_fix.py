#!/usr/bin/env python3
"""Simple menu mapping fix - recreate all mappings from scratch"""

import asyncio
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from config import settings
import uuid

async def simple_menu_fix():
    engine = create_async_engine(settings.database_url.replace('postgresql://', 'postgresql+asyncpg://'))
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with async_session() as session:
        print("=== SIMPLE MENU FIX ===")
        
        # Clear all existing mappings first
        await session.execute(text("DELETE FROM role_menu_item_mapping"))
        print("Cleared existing mappings")
        
        # Recreate mappings based on master role names
        # This approach avoids lazy loading issues
        
        # Get all combinations we need to create
        mappings_to_create = [
            # platform_admin gets everything
            ("platform_admin", "*"),
            # consumer_admin specific items
            ("consumer_admin", "dashboard"),
            ("consumer_admin", "agents"), 
            ("consumer_admin", "templates"),
            ("consumer_admin", "db_config"),
            ("consumer_admin", "db_schema"),
            ("consumer_admin", "api_key"),
            ("consumer_admin", "workspaces"),
            ("consumer_admin", "users"),
            ("consumer_admin", "view_profile"),
            ("consumer_admin", "theme"),
            # workspace_admin specific items
            ("workspace_admin", "dashboard"),
            ("workspace_admin", "agents"),
            ("workspace_admin", "templates"),
            ("workspace_admin", "users"),
            ("workspace_admin", "view_profile"),
            # workspace_user specific items
            ("workspace_user", "dashboard"),
            ("workspace_user", "agents"),
            ("workspace_user", "templates"),
            ("workspace_user", "view_profile")
        ]
        
        created_count = 0
        
        for master_role_name, menu_item_name in mappings_to_create:
            # Handle special case for platform_admin (* means all items)
            if menu_item_name == "*":
                # Get all menu items for platform_admin
                result = await session.execute(text('''
                    SELECT mi.id, wr.id as workspace_role_id
                    FROM menu_items mi
                    CROSS JOIN workspace_roles wr
                    JOIN master_roles mr ON wr.master_role_id = mr.id
                    WHERE mr.name = 'platform_admin' AND wr.is_system_role = true
                '''))
                rows = result.fetchall()
                
                for menu_item_id, workspace_role_id in rows:
                    mapping_id = uuid.uuid4()
                    await session.execute(text('''
                        INSERT INTO role_menu_item_mapping 
                        (id, workspace_role_id, menu_item_id, is_visible, is_enabled)
                        VALUES (:id, :wr_id, :mi_id, true, true)
                    '''), {
                        'id': str(mapping_id),
                        'wr_id': str(workspace_role_id),
                        'mi_id': str(menu_item_id)
                    })
                    created_count += 1
            else:
                # Handle specific menu items for other roles
                result = await session.execute(text('''
                    SELECT mi.id, wr.id as workspace_role_id
                    FROM menu_items mi
                    JOIN workspace_roles wr ON wr.is_system_role = true
                    JOIN master_roles mr ON wr.master_role_id = mr.id
                    WHERE mr.name = :role_name AND mi.name = :item_name
                '''), {
                    'role_name': master_role_name,
                    'item_name': menu_item_name
                })
                rows = result.fetchall()
                
                for menu_item_id, workspace_role_id in rows:
                    mapping_id = uuid.uuid4()
                    await session.execute(text('''
                        INSERT INTO role_menu_item_mapping 
                        (id, workspace_role_id, menu_item_id, is_visible, is_enabled)
                        VALUES (:id, :wr_id, :mi_id, true, true)
                    '''), {
                        'id': str(mapping_id),
                        'wr_id': str(workspace_role_id),
                        'mi_id': str(menu_item_id)
                    })
                    created_count += 1
        
        await session.commit()
        print(f"✅ Created {created_count} menu mappings")

if __name__ == "__main__":
    asyncio.run(simple_menu_fix())