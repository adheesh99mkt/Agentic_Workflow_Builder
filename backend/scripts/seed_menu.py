#!/usr/bin/env python3
"""
Seed script for database-driven menu system.
Creates menu categories and items based on the expected structure.

Menu Structure:
- Dashboard - all roles have permission
- Agents - all roles have permission (2 tab - My agents and Create Agents)
- Library(Templates) - all roles have permission
- All Developer menu - platform_admin and consumer_admin only have access
- Administration Category have 4 menus:
  1) Consumers - only platform_admin have access - this page gives details of consumer_admin role users - Saas app owner details
  2) Workspaces - only platform_admin and consumer_admin have access - platform admin can see all workspace, consumer_admin can see his tenants worksspace, that is workspace_admin workspace who are the children of that consumers.
  3) Users -> platform_admin - have all users access, consumer_admin - have access to all users under his application, workspace_admin - have access to only his users, that he invited.
- Settings/Profile group - 2 menus:
  1) Profile - all roles have access, all details of the logined user
  2) Theme - only platform_admin and consumer_admin have access
"""

import asyncio
import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from backend.database import get_db
from backend.models.db_class import (
    MenuCategory, MenuItem, RoleMenuItemMapping, 
    WorkspaceRole, MasterRole, MasterPermissionMenu
)


async def seed_menu_system(db: AsyncSession):
    """Seed the menu system with categories and items."""
    
    # 1. Create system menu categories
    categories_data = [
        {"name": "home", "display_name": "Home", "icon": "LayoutDashboard", "sort_order": 1},
        {"name": "studio", "display_name": "Studio", "icon": "Bot", "sort_order": 2},
        {"name": "developer", "display_name": "Developer", "icon": "Server", "sort_order": 3},
        {"name": "administration", "display_name": "Administration", "icon": "Shield", "sort_order": 4},
        {"name": "profile", "display_name": "Profile", "icon": "Users", "sort_order": 5},
    ]
    
    categories = {}
    for cat_data in categories_data:
        # Check if category already exists
        stmt = select(MenuCategory).where(MenuCategory.name == cat_data["name"])
        result = await db.execute(stmt)
        existing = result.scalars().first()
        
        if not existing:
            category = MenuCategory(**cat_data)
            db.add(category)
            await db.flush()  # Get the ID
            categories[cat_data["name"]] = category
            print(f"Created category: {cat_data['display_name']}")
        else:
            categories[cat_data["name"]] = existing
            print(f"Category already exists: {cat_data['display_name']}")

    # 2. Create menu items - Exact structure as per requirements
    menu_items_data = [
        # Home category
        # Dashboard -> /dashboard - ALL ROLES
        {
            "category_name": "home",
            "name": "dashboard",
            "display_name": "Dashboard",
            "url_pattern": "/api/v1/dashboard",
            "route": "/dashboard",
            "icon": "LayoutDashboard",
            "sort_order": 1,
            "permission_name": "view_dashboard",
            "allowed_roles": ["platform_admin", "consumer_admin", "workspace_admin", "workspace_user"]  # All roles
        },
        
        # Studio category -> /studio
        # Agents -> /studio/agents - ALL ROLES
        {
            "category_name": "studio",
            "name": "agents",
            "display_name": "Agents",
            "url_pattern": "/api/v1/agents",
            "route": "/studio/agents",
            "icon": "Bot",
            "sort_order": 1,
            "permission_name": "view_agents",
            "allowed_roles": ["platform_admin", "consumer_admin", "workspace_admin", "workspace_user"]  # All roles
        },
        # Templates -> /studio/templates - ALL ROLES
        {
            "category_name": "studio",
            "name": "templates",
            "display_name": "Templates",
            "url_pattern": "/api/v1/templates",
            "route": "/studio/templates",
            "icon": "Library",
            "sort_order": 2,
            "permission_name": "view_templates",
            "allowed_roles": ["platform_admin", "consumer_admin", "workspace_admin", "workspace_user"]  # All roles
        },
        
        # Developer category -> /developer
        # DB Config -> /developer/db_config - platform_admin + consumer_admin
        {
            "category_name": "developer",
            "name": "db_config",
            "display_name": "DB Config",
            "url_pattern": "/api/v1/db_config",
            "route": "/developer/db_config",
            "icon": "Server",
            "sort_order": 1,
            "permission_name": "view_db_config",
            "allowed_roles": ["platform_admin", "consumer_admin"]  # Only platform_admin and consumer_admin
        },
        # DB Schema -> /developer/db_schema - platform_admin + consumer_admin
        {
            "category_name": "developer",
            "name": "db_schema",
            "display_name": "DB Schema",
            "url_pattern": "/api/v1/db_schema",
            "route": "/developer/db_schema",
            "icon": "Database",
            "sort_order": 2,
            "permission_name": "view_db_schema",
            "allowed_roles": ["platform_admin", "consumer_admin"]  # Only platform_admin and consumer_admin
        },
        # API Key -> /developer/api_key - platform_admin + consumer_admin
        {
            "category_name": "developer",
            "name": "api_key",
            "display_name": "API Key",
            "url_pattern": "/api/v1/api_key",
            "route": "/developer/api_key",
            "icon": "Key",
            "sort_order": 3,
            "permission_name": "view_api_key",
            "allowed_roles": ["platform_admin", "consumer_admin"]  # Only platform_admin and consumer_admin
        },
        
        # Administration category -> /administration
        # Consumers -> /administration/consumers - ONLY platform_admin
        {
            "category_name": "administration",
            "name": "consumers",
            "display_name": "Consumers",
            "url_pattern": "/api/v1/consumers",
            "route": "/administration/consumers",
            "icon": "Building2",
            "sort_order": 1,
            "permission_name": "view_consumers",
            "allowed_roles": ["platform_admin"]  # Only platform_admin
        },
        # Workspaces -> /administration/workspaces - platform_admin + consumer_admin
        {
            "category_name": "administration",
            "name": "workspaces",
            "display_name": "Workspaces",
            "url_pattern": "/api/v1/workspaces",
            "route": "/administration/workspaces",
            "icon": "Building2",
            "sort_order": 2,
            "permission_name": "view_workspaces",
            "allowed_roles": ["platform_admin", "consumer_admin"]  # platform_admin and consumer_admin
        },
        # Users -> /administration/users - platform_admin + consumer_admin + workspace_admin
        {
            "category_name": "administration",
            "name": "users",
            "display_name": "Users",
            "url_pattern": "/api/v1/users",
            "route": "/administration/users",
            "icon": "Users",
            "sort_order": 3,
            "permission_name": "view_users",
            "allowed_roles": ["platform_admin", "consumer_admin", "workspace_admin"]  # All admin roles
        },
        
        # Profile category -> /profile
        # View Profile -> /profile/view - ALL ROLES
        {
            "category_name": "profile",
            "name": "view_profile",
            "display_name": "View Profile",
            "url_pattern": "/api/v1/profile/view",
            "route": "/profile/view",
            "icon": "Users",
            "sort_order": 1,
            "permission_name": "view_profile",
            "allowed_roles": ["platform_admin", "consumer_admin", "workspace_admin", "workspace_user"]  # All roles
        },
        # Theme -> /profile/theme - platform_admin + consumer_admin
        {
            "category_name": "profile",
            "name": "theme",
            "display_name": "Theme",
            "url_pattern": "/api/v1/profile/theme",
            "route": "/profile/theme",
            "icon": "Shield",
            "sort_order": 2,
            "permission_name": "manage_theme",
            "allowed_roles": ["platform_admin", "consumer_admin"]  # Only platform_admin and consumer_admin
        },
    ]
    
    menu_items = {}
    for item_data in menu_items_data:
        category = categories[item_data["category_name"]]
        
        # Check if item already exists
        stmt = select(MenuItem).where(MenuItem.name == item_data["name"])
        result = await db.execute(stmt)
        existing = result.scalars().first()
        
        if not existing:
            menu_item = MenuItem(
                category_id=category.id,
                name=item_data["name"],
                display_name=item_data["display_name"],
                url_pattern=item_data["url_pattern"],
                route=item_data["route"],
                icon=item_data["icon"],
                sort_order=item_data["sort_order"],
                permission_id=None  # Will be set if permission exists
            )
            db.add(menu_item)
            await db.flush()
            menu_items[item_data["name"]] = menu_item
            print(f"Created menu item: {item_data['display_name']}")
        else:
            menu_items[item_data["name"]] = existing
            print(f"Menu item already exists: {item_data['display_name']}")

    # 3. Map menu items to permissions if they exist
    for item_data in menu_items_data:
        menu_item = menu_items[item_data["name"]]
        
        # Find corresponding permission
        stmt = select(MasterPermissionMenu).where(
            MasterPermissionMenu.name == item_data["permission_name"]
        )
        result = await db.execute(stmt)
        permission = result.scalars().first()
        
        if permission:
            menu_item.permission_id = permission.id
            print(f"Mapped menu item {item_data['name']} to permission {item_data['permission_name']}")
        else:
            print(f"Warning: Permission {item_data['permission_name']} not found for menu item {item_data['name']}")

    # 4. Create role-menu item mappings for system roles based on allowed_roles
    # Get all workspace roles that reference system roles
    stmt = select(WorkspaceRole).where(WorkspaceRole.is_system_role == True)
    result = await db.execute(stmt)
    workspace_roles = result.scalars().all()
    
    for workspace_role in workspace_roles:
        if not workspace_role.master_role:
            continue
            
        role_name = workspace_role.master_role.name
        print(f"\nProcessing role: {role_name}")
        
        # Clear existing mappings for this workspace role
        stmt = select(RoleMenuItemMapping).where(
            RoleMenuItemMapping.workspace_role_id == workspace_role.id
        )
        result = await db.execute(stmt)
        existing_mappings = result.scalars().all()
        for mapping in existing_mappings:
            await db.delete(mapping)
        
        # Create new mappings based on allowed_roles
        for item_data in menu_items_data:
            allowed_roles = item_data.get("allowed_roles", [])
            
            if role_name in allowed_roles:
                menu_item = menu_items[item_data["name"]]
                mapping = RoleMenuItemMapping(
                    workspace_role_id=workspace_role.id,
                    menu_item_id=menu_item.id,
                    is_visible=True,
                    is_enabled=True
                )
                db.add(mapping)
                print(f"  ✓ {item_data['display_name']} -> {role_name}")
            else:
                print(f"  ✗ {item_data['display_name']} -> {role_name} (not allowed)")

    await db.commit()
    print("\n✅ Menu system seeded successfully!")
    print("\nMenu structure with role permissions:")
    print("=" * 60)
    print("Home:")
    print("  - Dashboard (/dashboard) -> ALL ROLES")
    print("Studio:")
    print("  - Agents (/studio/agents) -> ALL ROLES")
    print("  - Templates (/studio/templates) -> ALL ROLES")
    print("Developer:")
    print("  - DB Config (/developer/db_config) -> platform_admin, consumer_admin")
    print("  - DB Schema (/developer/db_schema) -> platform_admin, consumer_admin")
    print("  - API Key (/developer/api_key) -> platform_admin, consumer_admin")
    print("Administration:")
    print("  - Consumers (/administration/consumers) -> platform_admin")
    print("  - Workspaces (/administration/workspaces) -> platform_admin, consumer_admin")
    print("  - Users (/administration/users) -> platform_admin, consumer_admin, workspace_admin")
    print("Profile:")
    print("  - View Profile (/profile/view) -> ALL ROLES")
    print("  - Theme (/profile/theme) -> platform_admin, consumer_admin")
    print("=" * 60)


async def main():
    """Main function to run the seeding."""
    async for db in get_db():
        try:
            await seed_menu_system(db)
        except Exception as e:
            print(f"Error seeding menu system: {e}")
            await db.rollback()
        finally:
            await db.close()
        break  # Only run once


if __name__ == "__main__":
    asyncio.run(main())
