#!/usr/bin/env python3
"""Properly fix menu mappings for all workspace roles"""

import asyncio
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from config import settings
import uuid

async def proper_menu_fix():
    engine = create_async_engine(settings.database_url.replace('postgresql://', 'postgresql+asyncpg://'))
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with async_session() as session:
        print("=== PROPER MENU MAPPING FIX ===")
        
        # Define the correct permissions for each role (using actual menu item names)
        role_permissions = {
            "platform_admin": [
                "view_dashboard", "view_agents", "view_templates", 
                "view_db_config", "view_db_schema", "view_api_key",
                "view_consumers", "view_workspaces", "view_users",
                "view_profile", "manage_theme"
            ],
            "consumer_admin": [
                "view_dashboard", "view_agents", "view_templates",
                "view_db_config", "view_db_schema", "view_api_key",
                "view_workspaces", "view_users",
                "view_profile", "manage_theme"
            ],
            "workspace_admin": [
                "view_dashboard", "view_agents", "view_templates",
                "view_users", "view_profile"
            ],
            "workspace_user": [
                "view_dashboard", "view_agents", "view_templates", "view_profile"
            ]
        }
        
        total_created = 0
        
        # Process each role type
        for role_name, allowed_items in role_permissions.items():
            print(f"\nProcessing {role_name} ({len(allowed_items)} items)")
            
            # Get all system workspace roles for this master role
            result = await session.execute(text('''
                SELECT wr.id 
                FROM workspace_roles wr
                JOIN master_roles mr ON wr.master_role_id = mr.id
                WHERE mr.name = :role_name AND wr.is_system_role = true
            '''), {'role_name': role_name})
            
            workspace_roles = result.fetchall()
            print(f"  Found {len(workspace_roles)} workspace roles")
            
            # For each workspace role, ensure it has all required mappings
            for (workspace_role_id,) in workspace_roles:
                print(f"    Processing workspace role: {workspace_role_id}")
                
                # Get existing mappings for this workspace role
                existing_result = await session.execute(text('''
                    SELECT mi.name
                    FROM role_menu_item_mapping rmm
                    JOIN menu_items mi ON rmm.menu_item_id = mi.id
                    WHERE rmm.workspace_role_id = :wr_id
                '''), {'wr_id': workspace_role_id})
                
                existing_items = {row[0] for row in existing_result.fetchall()}
                print(f"      Existing items: {len(existing_items)} -> {existing_items}")
                
                # Create missing mappings
                created_for_role = 0
                for item_name in allowed_items:
                    if item_name not in existing_items:
                        # Get the menu item ID
                        item_result = await session.execute(text('''
                            SELECT id FROM menu_items WHERE name = :item_name
                        '''), {'item_name': item_name})
                        
                        item_row = item_result.fetchone()
                        if item_row:
                            menu_item_id = item_row[0]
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
                            created_for_role += 1
                            total_created += 1
                
                print(f"      Created {created_for_role} new mappings")
        
        await session.commit()
        print(f"\n✅ Total mappings created: {total_created}")

if __name__ == "__main__":
    asyncio.run(proper_menu_fix())