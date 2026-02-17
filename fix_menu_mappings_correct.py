#!/usr/bin/env python3
"""Correctly fix menu mappings with proper role permissions"""

import asyncio
from sqlalchemy import select
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from config import settings
from models import WorkspaceRole, MasterRole, MenuItem, RoleMenuItemMapping
import uuid

async def fix_menu_mappings_correct():
    engine = create_async_engine(settings.database_url.replace('postgresql://', 'postgresql+asyncpg://'))
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with async_session() as session:
        print("=== CORRECTLY FIXING MENU MAPPINGS ===")
        
        # Get all menu items first
        menu_items_result = await session.execute(select(MenuItem))
        all_menu_items = menu_items_result.scalars().all()
        menu_items_dict = {item.name: item for item in all_menu_items}
        
        print(f"Found {len(all_menu_items)} menu items")
        
        # Define correct role permissions (based on seed_menu.py allowed_roles)
        role_permissions = {
            "platform_admin": [
                "dashboard", "agents", "templates", 
                "db_config", "db_schema", "api_key",
                "consumers", "workspaces", "users",
                "view_profile", "theme"
            ],
            "consumer_admin": [
                "dashboard", "agents", "templates",
                "db_config", "db_schema", "api_key",
                "workspaces", "users",
                "view_profile", "theme"
            ],
            "workspace_admin": [
                "dashboard", "agents", "templates",
                "users", "view_profile"
            ],
            "workspace_user": [
                "dashboard", "agents", "templates", "view_profile"
            ]
        }
        
        # Get all system workspace roles with joined master roles
        ws_roles_result = await session.execute(
            select(WorkspaceRole)
            .join(MasterRole)
            .where(WorkspaceRole.is_system_role == True)
        )
        workspace_roles = ws_roles_result.scalars().all()
        
        print(f"Found {len(workspace_roles)} system workspace roles")
        
        total_mappings_created = 0
        
        for workspace_role in workspace_roles:
            if not workspace_role.master_role:
                continue
                
            master_role_name = workspace_role.master_role.name
            allowed_item_names = role_permissions.get(master_role_name, [])
            
            print(f"\nProcessing workspace role: {workspace_role.id} (master: {master_role_name})")
            print(f"  Should have {len(allowed_item_names)} menu items")
            
            # Get allowed menu items
            allowed_items = [menu_items_dict[name] for name in allowed_item_names if name in menu_items_dict]
            
            # Check existing mappings
            existing_mappings_result = await session.execute(
                select(RoleMenuItemMapping).where(
                    RoleMenuItemMapping.workspace_role_id == workspace_role.id
                )
            )
            existing_mappings = existing_mappings_result.scalars().all()
            existing_item_ids = {mapping.menu_item_id for mapping in existing_mappings}
            
            print(f"  Existing mappings: {len(existing_mappings)}")
            
            # Create missing mappings
            mappings_created = 0
            for menu_item in allowed_items:
                if menu_item.id not in existing_item_ids:
                    mapping = RoleMenuItemMapping(
                        id=uuid.uuid4(),
                        workspace_role_id=workspace_role.id,
                        menu_item_id=menu_item.id,
                        is_visible=True,
                        is_enabled=True
                    )
                    session.add(mapping)
                    mappings_created += 1
                    total_mappings_created += 1
            
            if mappings_created > 0:
                print(f"  Created {mappings_created} new mappings")
            else:
                print(f"  No new mappings needed")
        
        # Commit all changes
        await session.commit()
        print(f"\n✅ Menu mappings fixed successfully! Created {total_mappings_created} new mappings")

if __name__ == "__main__":
    asyncio.run(fix_menu_mappings_correct())