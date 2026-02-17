#!/usr/bin/env python3
"""Fix menu mappings by ensuring all workspace roles have proper menu item mappings"""

import asyncio
from sqlalchemy import text, select
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from config import settings
from models import WorkspaceRole, MasterRole, MenuItem, RoleMenuItemMapping
import uuid

async def fix_menu_mappings():
    engine = create_async_engine(settings.database_url.replace('postgresql://', 'postgresql+asyncpg://'))
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with async_session() as session:
        print("=== FIXING MENU MAPPINGS ===")
        
        # Get all system master roles
        master_roles_result = await session.execute(
            select(MasterRole).where(MasterRole.is_system_role == True)
        )
        master_roles = master_roles_result.scalars().all()
        
        print(f"Found {len(master_roles)} system master roles")
        
        for master_role in master_roles:
            print(f"\nProcessing master role: {master_role.name}")
            
            # Get all workspace roles for this master role
            ws_roles_result = await session.execute(
                select(WorkspaceRole).where(
                    WorkspaceRole.master_role_id == master_role.id,
                    WorkspaceRole.is_system_role == True
                )
            )
            workspace_roles = ws_roles_result.scalars().all()
            
            print(f"  Found {len(workspace_roles)} workspace roles")
            
            # Get menu items that should be visible to this role
            allowed_menu_items = await get_allowed_menu_items_for_role(session, master_role.name)
            print(f"  Role should have {len(allowed_menu_items)} menu items")
            
            for workspace_role in workspace_roles:
                print(f"    Checking workspace role: {workspace_role.id}")
                
                # Check existing mappings
                existing_mappings_result = await session.execute(
                    select(RoleMenuItemMapping).where(
                        RoleMenuItemMapping.workspace_role_id == workspace_role.id
                    )
                )
                existing_mappings = existing_mappings_result.scalars().all()
                
                print(f"      Existing mappings: {len(existing_mappings)}")
                
                # Create missing mappings
                mappings_created = 0
                for menu_item in allowed_menu_items:
                    # Check if mapping already exists
                    existing = any(
                        mapping.menu_item_id == menu_item.id 
                        for mapping in existing_mappings
                    )
                    
                    if not existing:
                        mapping = RoleMenuItemMapping(
                            id=uuid.uuid4(),
                            workspace_role_id=workspace_role.id,
                            menu_item_id=menu_item.id,
                            is_visible=True,
                            is_enabled=True
                        )
                        session.add(mapping)
                        mappings_created += 1
                
                if mappings_created > 0:
                    print(f"      Created {mappings_created} new mappings")
                else:
                    print(f"      No new mappings needed")
        
        # Commit all changes
        await session.commit()
        print("\n✅ Menu mappings fixed successfully!")

async def get_allowed_menu_items_for_role(session, role_name):
    """Get menu items that should be visible to a specific role"""
    
    # Define role permissions (same as in seed_menu.py)
    role_permissions = {
        "platform_admin": ["dashboard", "agents", "templates", "db_config", "db_schema", "api_key", "consumers", "workspaces", "users", "view_profile", "theme"],
        "consumer_admin": ["dashboard", "agents", "templates", "db_config", "db_schema", "api_key", "workspaces", "users", "view_profile", "theme"],
        "workspace_admin": ["dashboard", "agents", "templates", "users", "view_profile"],
        "workspace_user": ["dashboard", "agents", "templates", "view_profile"]
    }
    
    allowed_names = role_permissions.get(role_name, [])
    
    if not allowed_names:
        return []
    
    # Get menu items by name
    result = await session.execute(
        select(MenuItem).where(MenuItem.name.in_(allowed_names))
    )
    return result.scalars().all()

if __name__ == "__main__":
    asyncio.run(fix_menu_mappings())