#!/usr/bin/env python3
"""
Script to update menu mappings based on role permissions
"""

import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy import select
from models import WorkspaceRole, MenuItem, RoleMenuItemMapping, MasterRole
from config import settings


async def update_menu_mappings():
    # Create async engine
    engine = create_async_engine(settings.database_url.replace('postgresql://', 'postgresql+asyncpg://'))
    
    async with AsyncSession(engine) as session:
        # Get all system workspace roles
        roles_result = await session.execute(
            select(WorkspaceRole).where(WorkspaceRole.is_system_role == True)
        )
        workspace_roles = roles_result.scalars().all()
        
        print("Updating menu mappings for workspace roles...")
        
        for workspace_role in workspace_roles:
            if workspace_role.master_role_id:
                role_result = await session.execute(
                    select(MasterRole).where(MasterRole.id == workspace_role.master_role_id)
                )
                master_role = role_result.scalar()
                
                if master_role:
                    print(f'Processing role: {master_role.name}')
                    
                    # Clear existing mappings for this workspace role
                    existing_mappings = await session.execute(
                        select(RoleMenuItemMapping).where(
                            RoleMenuItemMapping.workspace_role_id == workspace_role.id
                        )
                    )
                    for mapping in existing_mappings.scalars():
                        await session.delete(mapping)
                    
                    # Define role permissions based on requirements
                    role_permissions = {
                        'platform_admin': ['dashboard', 'agents', 'templates', 'db_config', 'db_schema', 'api_key', 'consumers', 'workspaces', 'users', 'view_profile', 'theme'],
                        'consumer_admin': ['dashboard', 'agents', 'templates', 'db_config', 'db_schema', 'api_key', 'workspaces', 'users', 'view_profile', 'theme'],
                        'workspace_admin': ['dashboard', 'agents', 'templates', 'users', 'view_profile'],
                        'workspace_user': ['dashboard', 'agents', 'templates', 'view_profile']
                    }
                    
                    # For each role, get all menu items and check if they should be visible
                    allowed_items = role_permissions.get(master_role.name, [])
                    print(f'    Allowed items for {master_role.name}: {allowed_items}')
                    
                    if allowed_items:
                        # Get menu items that should be visible to this role
                        menu_items_result = await session.execute(
                            select(MenuItem).where(MenuItem.name.in_(allowed_items))
                        )
                        
                        menu_items = menu_items_result.scalars().all()  # Get all menu items
                        for menu_item in menu_items:
                            mapping = RoleMenuItemMapping(
                                workspace_role_id=workspace_role.id,
                                menu_item_id=menu_item.id,
                                is_visible=True,
                                is_enabled=True
                            )
                            session.add(mapping)
                            print(f'  Added {menu_item.name} -> {master_role.name}')
        
        await session.commit()
        print('\n✅ Menu mappings updated successfully!')
        
        # Close the engine
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(update_menu_mappings())