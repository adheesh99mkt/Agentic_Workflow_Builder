#!/usr/bin/env python3
"""
Menu and Role Setup Script
This script sets up menu items, roles, and mappings without clearing existing data.
Useful for updating configurations on an existing database.
"""

import asyncio
import uuid
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy import select
from models import MasterRole, MenuCategory, MenuItem, RoleMenuItemMapping, WorkspaceRole
from config import settings

async def setup_menu_and_roles():
    """Setup menu items and role mappings"""
    engine = create_async_engine(settings.database_url.replace('postgresql://', 'postgresql+asyncpg://'))
    
    async with AsyncSession(engine) as session:
        print("🚀 Starting menu and role setup...")
        
        # 1. Ensure master roles exist
        print("👤 Checking master roles...")
        master_roles = await ensure_master_roles(session)
        
        # 2. Ensure menu categories exist
        print("📂 Checking menu categories...")
        menu_categories = await ensure_menu_categories(session)
        
        # 3. Ensure menu items exist
        print("📋 Checking menu items...")
        menu_items = await ensure_menu_items(session, menu_categories)
        
        # 4. Update role-menu mappings
        print("🔗 Updating role-menu mappings...")
        await update_role_menu_mappings(session, master_roles, menu_items)
        
        await session.commit()
        print("✅ Menu and role setup completed successfully!")
        
        # Close the engine
        await engine.dispose()

async def ensure_master_roles(session: AsyncSession):
    """Ensure all master roles exist"""
    roles_config = [
        ('platform_admin', 'Platform Admin', 1),
        ('consumer_admin', 'Consumer Admin', 2),
        ('workspace_admin', 'Workspace Admin', 3),
        ('workspace_user', 'Workspace User', 4)
    ]
    
    master_roles = {}
    for name, display_name, level in roles_config:
        result = await session.execute(select(MasterRole).where(MasterRole.name == name))
        role = result.scalars().first()
        
        if not role:
            role = MasterRole(
                id=uuid.uuid4(),
                name=name,
                display_name=display_name,
                description=f'{display_name} role',
                keycloak_role_name=name,
                is_system_role=True,
                hierarchy_level=level
            )
            session.add(role)
            print(f"  Created master role: {display_name}")
        else:
            print(f"  Found existing master role: {display_name}")
        
        master_roles[name] = role
    
    return master_roles

async def ensure_menu_categories(session: AsyncSession):
    """Ensure all menu categories exist"""
    categories_config = [
        ('home', 'Home', 'LayoutDashboard', 1),
        ('studio', 'Studio', 'Bot', 2),
        ('developer', 'Developer', 'Code', 3),
        ('administration', 'Administration', 'Shield', 4),
        ('settings', 'Settings', 'Settings', 5)
    ]
    
    menu_categories = {}
    for name, display_name, icon, sort_order in categories_config:
        result = await session.execute(select(MenuCategory).where(MenuCategory.name == name))
        category = result.scalars().first()
        
        if not category:
            category = MenuCategory(
                id=uuid.uuid4(),
                name=name,
                display_name=display_name,
                icon=icon,
                sort_order=sort_order,
                is_system_category=True,
                is_active=True
            )
            session.add(category)
            print(f"  Created menu category: {display_name}")
        else:
            print(f"  Found existing menu category: {display_name}")
        
        menu_categories[name] = category
    
    return menu_categories

async def ensure_menu_items(session: AsyncSession, categories):
    """Ensure all menu items exist"""
    items_config = [
        # Home
        ('home', 'view_dashboard', 'Dashboard', '/api/v1/home/dashboard', '/home/dashboard', 'LayoutDashboard', 1),
        # Studio
        ('studio', 'view_agents', 'Agents', '/api/v1/studio/agents', '/studio/agents', 'Bot', 1),
        ('studio', 'view_templates', 'Templates', '/api/v1/studio/templates', '/studio/templates', 'Library', 2),
        # Developer
        ('developer', 'view_db_config', 'DB Config', '/api/v1/developer/db_config', '/developer/db_config', 'Database', 1),
        ('developer', 'view_db_schema', 'DB Schema', '/api/v1/developer/db_schema', '/developer/db_schema', 'Table', 2),
        ('developer', 'view_api_key', 'API Key', '/api/v1/developer/api_key', '/developer/api_key', 'Key', 3),
        # Administration
        ('administration', 'view_consumers', 'Consumers', '/api/v1/administration/consumers', '/administration/consumers', 'Building2', 1),
        ('administration', 'view_workspaces', 'Workspaces', '/api/v1/administration/workspaces', '/administration/workspaces', 'Building2', 2),
        ('administration', 'view_users', 'Users', '/api/v1/administration/users', '/administration/users', 'Users', 3),
        ('administration', 'view_roles', 'Roles', '/api/v1/administration/roles', '/administration/roles', 'Shield', 4),
        # Settings
        ('settings', 'profile', 'Profile', '/api/v1/profile/view', '/profile/view', 'User', 1),
        ('settings', 'manage_theme', 'Theme', '/api/v1/profile/theme', '/profile/theme', 'Palette', 2)
    ]
    
    menu_items = {}
    for category_name, name, display_name, url_pattern, route, icon, sort_order in items_config:
        result = await session.execute(select(MenuItem).where(MenuItem.name == name))
        item = result.scalars().first()
        
        if not item:
            item = MenuItem(
                id=uuid.uuid4(),
                category_id=categories[category_name].id,
                name=name,
                display_name=display_name,
                url_pattern=url_pattern,
                route=route,
                icon=icon,
                sort_order=sort_order,
                is_menu_item=True,
                is_active=True
            )
            session.add(item)
            print(f"  Created menu item: {display_name}")
        else:
            print(f"  Found existing menu item: {display_name}")
        
        menu_items[name] = item
    
    return menu_items

async def update_role_menu_mappings(session: AsyncSession, master_roles, menu_items):
    """Update role-menu mappings based on current access rules"""
    
    # Define current role permissions
    role_permissions = {
        'platform_admin': [
            'view_dashboard', 'view_agents', 'view_templates',
            'view_db_config', 'view_db_schema', 'view_api_key',
            'view_consumers', 'view_workspaces', 'view_users', 'view_roles',
            'profile', 'manage_theme'
        ],
        'consumer_admin': [
            'view_dashboard', 'view_agents', 'view_templates',
            'view_db_config', 'view_db_schema', 'view_api_key',
            'view_workspaces', 'view_users', 'view_roles',
            'profile', 'manage_theme'
        ],
        'workspace_admin': [
            'view_dashboard', 'view_agents', 'view_templates',
            'view_users', 'view_roles',
            'profile'
        ],
        'workspace_user': [
            'view_dashboard', 'view_agents', 'view_templates',
            'profile'
        ]
    }
    
    print("  Updating role-menu mappings:")
    for role_name, allowed_items in role_permissions.items():
        master_role = master_roles[role_name]
        print(f"    {master_role.display_name}: {len(allowed_items)} items")
        
        # Get all workspace roles for this master role
        workspace_roles_result = await session.execute(
            select(WorkspaceRole).where(WorkspaceRole.master_role_id == master_role.id)
        )
        workspace_roles = workspace_roles_result.scalars().all()
        
        for workspace_role in workspace_roles:
            # Clear existing mappings for this workspace role
            existing_mappings_result = await session.execute(
                select(RoleMenuItemMapping).where(
                    RoleMenuItemMapping.workspace_role_id == workspace_role.id
                )
            )
            existing_mappings = existing_mappings_result.scalars().all()
            
            for mapping in existing_mappings:
                await session.delete(mapping)
            
            # Create new mappings
            for item_name in allowed_items:
                if item_name in menu_items:
                    mapping = RoleMenuItemMapping(
                        workspace_role_id=workspace_role.id,
                        menu_item_id=menu_items[item_name].id,
                        is_visible=True,
                        is_enabled=True
                    )
                    session.add(mapping)

if __name__ == "__main__":
    print("🔧 Menu and Role Setup Script")
    print("=" * 40)
    asyncio.run(setup_menu_and_roles())
    print("=" * 40)
    print("🎉 Setup complete!")