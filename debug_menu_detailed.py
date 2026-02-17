#!/usr/bin/env python3
"""Debug menu retrieval step by step"""

import asyncio
import uuid
from sqlalchemy import text, select
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker, joinedload
from config import settings
from models import User, WorkspaceRole, MasterRole, MenuItem, RoleMenuItemMapping, MenuCategory

async def debug_menu_retrieval():
    engine = create_async_engine(settings.database_url.replace('postgresql://', 'postgresql+asyncpg://'))
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with async_session() as session:
        # Get a sample user
        result = await session.execute(text('SELECT keycloak_id, workspace_role_id FROM users LIMIT 1'))
        user_row = result.fetchone()
        
        if not user_row:
            print('No users found in database')
            return
            
        user_id = str(user_row[0])
        workspace_role_id = user_row[1]
        print(f'User ID: {user_id}')
        print(f'Workspace Role ID: {workspace_role_id}')
        
        # Step 1: Get user
        stmt = select(User).where(User.keycloak_id == uuid.UUID(user_id))
        result = await session.execute(stmt)
        user = result.scalars().first()
        print(f'User found: {user is not None}')
        if user:
            print(f'  User workspace_role_id: {user.workspace_role_id}')
        
        # Step 2: Get workspace role
        stmt = select(WorkspaceRole).where(WorkspaceRole.id == workspace_role_id)
        result = await session.execute(stmt)
        workspace_role = result.scalars().first()
        print(f'Workspace role found: {workspace_role is not None}')
        if workspace_role:
            print(f'  Workspace role master_role_id: {workspace_role.master_role_id}')
            
            # Step 3: Get master role
            if workspace_role.master_role_id:
                stmt = select(MasterRole).where(MasterRole.id == workspace_role.master_role_id)
                result = await session.execute(stmt)
                master_role = result.scalars().first()
                print(f'Master role found: {master_role is not None}')
                if master_role:
                    print(f'  Master role name: {master_role.name}')
                    print(f'  Is platform admin: {master_role.name == "platform_admin"}')
        
        # Step 4: Check role-menu mappings for this workspace role
        print('\nChecking role-menu mappings:')
        mapping_stmt = select(RoleMenuItemMapping).where(
            RoleMenuItemMapping.workspace_role_id == workspace_role_id,
            RoleMenuItemMapping.is_visible == True
        )
        result = await session.execute(mapping_stmt)
        mappings = result.scalars().all()
        print(f'Found {len(mappings)} visible mappings for this workspace role')
        
        for mapping in mappings[:5]:  # Show first 5
            print(f'  Mapping: workspace_role_id={mapping.workspace_role_id}, menu_item_id={mapping.menu_item_id}')
            
            # Get the menu item details
            item_stmt = select(MenuItem).where(MenuItem.id == mapping.menu_item_id)
            item_result = await session.execute(item_stmt)
            menu_item = item_result.scalars().first()
            if menu_item:
                print(f'    Menu item: {menu_item.name} ({menu_item.display_name})')
        
        # Step 5: Try the actual query that's failing
        print('\nExecuting the actual menu query:')
        stmt = (
            select(MenuItem)
            .options(joinedload(MenuItem.category))
            .join(RoleMenuItemMapping)
            .join(MenuCategory)
            .where(
                RoleMenuItemMapping.workspace_role_id == workspace_role_id,
                RoleMenuItemMapping.is_visible == True,
                MenuItem.is_active == True,
                MenuCategory.is_active == True
            )
            .order_by(MenuCategory.sort_order, MenuItem.sort_order)
        )
        
        try:
            result = await session.execute(stmt)
            menu_items = result.scalars().all()
            print(f'Query returned {len(menu_items)} menu items')
            
            for item in menu_items:
                print(f'  - {item.name} ({item.display_name}) - Category: {item.category.name if item.category else "None"}')
                
        except Exception as e:
            print(f'Query failed with error: {e}')
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(debug_menu_retrieval())