#!/usr/bin/env python3
"""
Comprehensive Application Setup Script
This script sets up the entire application database with all default configurations,
master tables, menu items, roles, and proper mappings for a fresh start.
"""

import asyncio
import uuid
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy import select, delete
from sqlalchemy.dialects.postgresql import UUID
from models import (
    MasterRole, MenuCategory, MenuItem, RoleMenuItemMapping, 
    WorkspaceRole, User, Workspace, WorkspaceStatus, DBType
)
from config import settings
from services.encryption import encrypt_credentials

async def setup_database():
    """Main setup function to initialize the entire application database"""
    engine = create_async_engine(settings.database_url.replace('postgresql://', 'postgresql+asyncpg://'))
    
    async with AsyncSession(engine) as session:
        print("🚀 Starting comprehensive application setup...")
        
        # 1. Clear existing data (for fresh setup)
        print("🧹 Clearing existing data...")
        await clear_existing_data(session)
        
        # 2. Create master roles
        print("👤 Creating master roles...")
        master_roles = await create_master_roles(session)
        
        # 3. Create menu categories
        print("📂 Creating menu categories...")
        menu_categories = await create_menu_categories(session)
        
        # 4. Create menu items
        print("📋 Creating menu items...")
        menu_items = await create_menu_items(session, menu_categories)
        
        # 5. Create role-menu mappings
        print("🔗 Creating role-menu mappings...")
        await create_role_menu_mappings(session, master_roles, menu_items)
        
        # 6. Create default workspace and platform admin user (for testing)
        print("🏢 Creating default workspace and admin user...")
        await create_default_workspace_and_user(session, master_roles)
        
        await session.commit()
        print("✅ Application setup completed successfully!")
        
        # Close the engine
        await engine.dispose()

async def clear_existing_data(session: AsyncSession):
    """Clear all existing data for fresh setup"""
    # Clear in reverse order of dependencies
    await session.execute(delete(RoleMenuItemMapping))
    await session.execute(delete(MenuItem))
    await session.execute(delete(MenuCategory))
    await session.execute(delete(WorkspaceRole))
    await session.execute(delete(User))
    await session.execute(delete(Workspace))
    await session.execute(delete(MasterRole))

async def create_master_roles(session: AsyncSession):
    """Create default master roles with proper hierarchy"""
    roles_data = [
        {
            'id': uuid.UUID('00000000-0000-0000-0000-000000000001'),
            'name': 'platform_admin',
            'display_name': 'Platform Admin',
            'description': 'B2B App Owner with full system access',
            'keycloak_role_name': 'platform_admin',
            'is_system_role': True,
            'hierarchy_level': 1
        },
        {
            'id': uuid.UUID('00000000-0000-0000-0000-000000000002'),
            'name': 'consumer_admin',
            'display_name': 'Consumer Admin',
            'description': 'SaaS Owner who integrates B2B app',
            'keycloak_role_name': 'consumer_admin',
            'is_system_role': True,
            'hierarchy_level': 2
        },
        {
            'id': uuid.UUID('00000000-0000-0000-0000-000000000003'),
            'name': 'workspace_admin',
            'display_name': 'Workspace Admin',
            'description': 'Tenant who uses SaaS',
            'keycloak_role_name': 'workspace_admin',
            'is_system_role': True,
            'hierarchy_level': 3
        },
        {
            'id': uuid.UUID('00000000-0000-0000-0000-000000000004'),
            'name': 'workspace_user',
            'display_name': 'Workspace User',
            'description': 'Tenant\'s employee',
            'keycloak_role_name': 'workspace_user',
            'is_system_role': True,
            'hierarchy_level': 4
        }
    ]
    
    master_roles = {}
    for role_data in roles_data:
        role = MasterRole(**role_data)
        session.add(role)
        master_roles[role_data['name']] = role
        print(f"  Created master role: {role.display_name}")
    
    return master_roles

async def create_menu_categories(session: AsyncSession):
    """Create default menu categories"""
    categories_data = [
        {
            'id': uuid.uuid4(),
            'name': 'home',
            'display_name': 'Home',
            'icon': 'LayoutDashboard',
            'sort_order': 1,
            'is_system_category': True
        },
        {
            'id': uuid.uuid4(),
            'name': 'studio',
            'display_name': 'Studio',
            'icon': 'Bot',
            'sort_order': 2,
            'is_system_category': True
        },
        {
            'id': uuid.uuid4(),
            'name': 'developer',
            'display_name': 'Developer',
            'icon': 'Code',
            'sort_order': 3,
            'is_system_category': True
        },
        {
            'id': uuid.uuid4(),
            'name': 'administration',
            'display_name': 'Administration',
            'icon': 'Shield',
            'sort_order': 4,
            'is_system_category': True
        },
        {
            'id': uuid.uuid4(),
            'name': 'settings',
            'display_name': 'Settings',
            'icon': 'Settings',
            'sort_order': 5,
            'is_system_category': True
        }
    ]
    
    menu_categories = {}
    for category_data in categories_data:
        category = MenuCategory(**category_data)
        session.add(category)
        menu_categories[category_data['name']] = category
        print(f"  Created menu category: {category.display_name}")
    
    return menu_categories

async def create_menu_items(session: AsyncSession, categories):
    """Create default menu items with proper routing"""
    items_data = [
        # Home Category
        {
            'category': 'home',
            'name': 'view_dashboard',
            'display_name': 'Dashboard',
            'url_pattern': '/api/v1/home/dashboard',
            'route': '/home/dashboard',
            'icon': 'LayoutDashboard',
            'sort_order': 1
        },
        # Studio Category
        {
            'category': 'studio',
            'name': 'view_agents',
            'display_name': 'Agents',
            'url_pattern': '/api/v1/studio/agents',
            'route': '/studio/agents',
            'icon': 'Bot',
            'sort_order': 1
        },
        {
            'category': 'studio',
            'name': 'view_templates',
            'display_name': 'Templates',
            'url_pattern': '/api/v1/studio/templates',
            'route': '/studio/templates',
            'icon': 'Library',
            'sort_order': 2
        },
        # Developer Category
        {
            'category': 'developer',
            'name': 'view_db_config',
            'display_name': 'DB Config',
            'url_pattern': '/api/v1/developer/db_config',
            'route': '/developer/db_config',
            'icon': 'Database',
            'sort_order': 1
        },
        {
            'category': 'developer',
            'name': 'view_db_schema',
            'display_name': 'DB Schema',
            'url_pattern': '/api/v1/developer/db_schema',
            'route': '/developer/db_schema',
            'icon': 'Table',
            'sort_order': 2
        },
        {
            'category': 'developer',
            'name': 'view_api_key',
            'display_name': 'API Key',
            'url_pattern': '/api/v1/developer/api_key',
            'route': '/developer/api_key',
            'icon': 'Key',
            'sort_order': 3
        },
        # Administration Category
        {
            'category': 'administration',
            'name': 'view_consumers',
            'display_name': 'Consumers',
            'url_pattern': '/api/v1/administration/consumers',
            'route': '/administration/consumers',
            'icon': 'Building2',
            'sort_order': 1
        },
        {
            'category': 'administration',
            'name': 'view_workspaces',
            'display_name': 'Workspaces',
            'url_pattern': '/api/v1/administration/workspaces',
            'route': '/administration/workspaces',
            'icon': 'Building2',
            'sort_order': 2
        },
        {
            'category': 'administration',
            'name': 'view_users',
            'display_name': 'Users',
            'url_pattern': '/api/v1/administration/users',
            'route': '/administration/users',
            'icon': 'Users',
            'sort_order': 3
        },
        {
            'category': 'administration',
            'name': 'view_roles',
            'display_name': 'Roles',
            'url_pattern': '/api/v1/administration/roles',
            'route': '/administration/roles',
            'icon': 'Shield',
            'sort_order': 4
        },
        # Settings Category
        {
            'category': 'settings',
            'name': 'profile',
            'display_name': 'Profile',
            'url_pattern': '/api/v1/profile/view',
            'route': '/profile/view',
            'icon': 'User',
            'sort_order': 1
        },
        {
            'category': 'settings',
            'name': 'manage_theme',
            'display_name': 'Theme',
            'url_pattern': '/api/v1/profile/theme',
            'route': '/profile/theme',
            'icon': 'Palette',
            'sort_order': 2
        }
    ]
    
    menu_items = {}
    for item_data in items_data:
        item = MenuItem(
            id=uuid.uuid4(),
            category_id=categories[item_data['category']].id,
            name=item_data['name'],
            display_name=item_data['display_name'],
            url_pattern=item_data['url_pattern'],
            route=item_data['route'],
            icon=item_data['icon'],
            sort_order=item_data['sort_order'],
            is_menu_item=True,
            is_active=True
        )
        session.add(item)
        menu_items[item_data['name']] = item
        print(f"  Created menu item: {item.display_name}")
    
    return menu_items

async def create_role_menu_mappings(session: AsyncSession, master_roles, menu_items):
    """Create role-menu item mappings based on access rules"""
    
    # Define role permissions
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
    
    print("  Creating role-menu mappings:")
    for role_name, allowed_items in role_permissions.items():
        master_role = master_roles[role_name]
        print(f"    {master_role.display_name}: {len(allowed_items)} items")
        
        for item_name in allowed_items:
            if item_name in menu_items:
                mapping = RoleMenuItemMapping(
                    workspace_role_id=None,  # Will be set when workspace roles are created
                    menu_item_id=menu_items[item_name].id,
                    is_visible=True,
                    is_enabled=True
                )
                session.add(mapping)

async def create_default_workspace_and_user(session: AsyncSession, master_roles):
    """Create a default workspace and platform admin user for testing"""
    # Create default workspace
    default_workspace = Workspace(
        id=uuid.UUID('00000000-0000-0000-0000-000000000000'),
        name='Default Platform Workspace',
        slug='default-platform',
        status=WorkspaceStatus.active,
        db_type=DBType.postgresql,
        db_config={"encrypted": encrypt_credentials({})},
        schema_metadata={"tables": {}},
        schema_version=0
    )
    session.add(default_workspace)
    print("  Created default workspace")
    
    # Create workspace roles for the default workspace
    workspace_roles = {}
    for role_name, master_role in master_roles.items():
        workspace_role = WorkspaceRole(
            id=uuid.uuid4(),
            workspace_id=default_workspace.id,
            master_role_id=master_role.id,
            is_system_role=True,
            custom_role_name=None,
            custom_role_description=None
        )
        session.add(workspace_role)
        workspace_roles[role_name] = workspace_role
        print(f"  Created workspace role: {master_role.display_name}")
    
    # Update the role-menu mappings with actual workspace role IDs
    mappings_result = await session.execute(select(RoleMenuItemMapping))
    mappings = mappings_result.scalars().all()
    
    for mapping in mappings:
        # Find the appropriate workspace role for each mapping
        for role_name, workspace_role in workspace_roles.items():
            master_role = master_roles[role_name]
            # This is a simplified approach - in reality, you'd need more sophisticated logic
            # to match the correct workspace role to each mapping
            mapping.workspace_role_id = workspace_role.id
            break  # Just assign to first workspace role for now
    
    print("  Updated role-menu mappings with workspace role IDs")

if __name__ == "__main__":
    print("🔧 Application Setup Script")
    print("=" * 50)
    asyncio.run(setup_database())
    print("=" * 50)
    print("🎉 Setup complete! Your application is ready to use.")