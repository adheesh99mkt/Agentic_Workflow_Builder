#!/usr/bin/env python3
"""
Sync seed script for database-driven menu system.
Creates menu categories and items based on the expected structure.
"""

import sys
import os

# Add the project root to Python path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from sqlalchemy import create_engine, text, select
from sqlalchemy.orm import sessionmaker
from config import settings
from models import Base
from models.menu import MenuCategory, MenuItem, RoleMenuItemMapping
from models import WorkspaceRole, MasterRole, MasterPermissionMenu


def seed_menu_system_sync(session):
    """Seed the menu system with categories and items (sync version)."""
    
    # 1. Create system menu categories
    categories_data = [
        {"name": "home", "display_name": "Home", "icon": "LayoutDashboard", "sort_order": 1},
        {"name": "studio", "display_name": "Studio", "icon": "BotIcon", "sort_order": 2},
        {"name": "developer", "display_name": "Developer", "icon": "Server", "sort_order": 3},
        {"name": "administration", "display_name": "Administration", "icon": "Building2", "sort_order": 4},
        {"name": "profile", "display_name": "Profile", "icon": "UserIcon", "sort_order": 5},
    ]
    
    categories = {}
    for cat_data in categories_data:
        # Check if category already exists
        existing = session.execute(
            select(MenuCategory).where(MenuCategory.name == cat_data["name"])
        ).scalar_one_or_none()
        
        if not existing:
            category = MenuCategory(**cat_data)
            session.add(category)
            session.flush()  # Get the ID
            categories[cat_data["name"]] = category
            print(f"Created category: {cat_data['display_name']}")
        else:
            categories[cat_data["name"]] = existing
            print(f"Category already exists: {cat_data['display_name']}")

    # 2. Create menu items
    menu_items_data = [
        # Home category
        {
            "category_name": "home",
            "name": "view_dashboard",
            "display_name": "Dashboard",
            "url_pattern": "/api/v1/dashboard",
            "route": "/dashboard",
            "icon": "LayoutDashboard",
            "sort_order": 1,
            "permission_name": "view_dashboard"
        },
        
        # Studio category
        {
            "category_name": "studio",
            "name": "view_agents",
            "display_name": "Agents",
            "url_pattern": "/api/v1/agents",
            "route": "/studio/agents",
            "icon": "BotIcon",
            "sort_order": 1,
            "permission_name": "view_agents"
        },
        {
            "category_name": "studio",
            "name": "view_templates",
            "display_name": "Templates",
            "url_pattern": "/api/v1/templates",
            "route": "/studio/templates",
            "icon": "TemplateIcon",
            "sort_order": 2,
            "permission_name": "view_templates"
        },
        
        # Developer category
        {
            "category_name": "developer",
            "name": "view_db_config",
            "display_name": "DB Config",
            "url_pattern": "/api/v1/developer/db_config",
            "route": "/developer/db_config",
            "icon": "MonitorCog",
            "sort_order": 1,
            "permission_name": "view_db_config"
        },
        {
            "category_name": "developer",
            "name": "view_db_schema",
            "display_name": "DB Schema",
            "url_pattern": "/api/v1/developer/db_schema",
            "route": "/developer/db_schema",
            "icon": "Database",
            "sort_order": 2,
            "permission_name": "view_db_schema"
        },
        {
            "category_name": "developer",
            "name": "view_api_key",
            "display_name": "API Key",
            "url_pattern": "/api/v1/developer/api_key",
            "route": "/developer/api_key",
            "icon": "Key",
            "sort_order": 3,
            "permission_name": "view_api_key"
        },
        
        # Administration category
        {
            "category_name": "administration",
            "name": "view_administration",
            "display_name": "Administration",
            "url_pattern": "/api/v1/administration",
            "route": "/administration",
            "icon": "Building2",
            "sort_order": 1,
            "permission_name": "view_administration"
        },
        {
            "category_name": "administration",
            "name": "view_workspaces",
            "display_name": "Workspaces",
            "url_pattern": "/api/v1/administration/workspaces",
            "route": "/administration/workspaces",
            "icon": "BuildingIcon",
            "sort_order": 2,
            "permission_name": "view_workspaces"
        },
        {
            "category_name": "administration",
            "name": "view_users",
            "display_name": "Users",
            "url_pattern": "/api/v1/administration/users",
            "route": "/administration/users",
            "icon": "UserIcon",
            "sort_order": 3,
            "permission_name": "view_users"
        },
        
        # Profile category
        {
            "category_name": "profile",
            "name": "view_profile",
            "display_name": "View Profile",
            "url_pattern": "/api/v1/profile/view",
            "route": "/profile/view",
            "icon": "UserIcon",
            "sort_order": 1,
            "permission_name": "view_profile"
        },
        {
            "category_name": "profile",
            "name": "manage_theme",
            "display_name": "Theme",
            "url_pattern": "/api/v1/profile/theme",
            "route": "/profile/theme",
            "icon": "Palette",
            "sort_order": 2,
            "permission_name": "manage_theme"
        },
    ]
    
    menu_items = {}
    for item_data in menu_items_data:
        category = categories[item_data["category_name"]]
        
        # Check if item already exists
        existing = session.execute(
            select(MenuItem).where(MenuItem.name == item_data["name"])
        ).scalar_one_or_none()
        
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
            session.add(menu_item)
            session.flush()
            menu_items[item_data["name"]] = menu_item
            print(f"Created menu item: {item_data['display_name']}")
        else:
            menu_items[item_data["name"]] = existing
            print(f"Menu item already exists: {item_data['display_name']}")

    # 3. Map menu items to permissions if they exist
    for item_data in menu_items_data:
        menu_item = menu_items[item_data["name"]]
        
        # Find corresponding permission
        permission = session.execute(
            select(MasterPermissionMenu).where(
                MasterPermissionMenu.name == item_data["permission_name"]
            )
        ).scalar_one_or_none()
        
        if permission:
            menu_item.permission_id = permission.id
            print(f"Mapped menu item {item_data['name']} to permission {item_data['permission_name']}")
        else:
            print(f"Warning: Permission {item_data['permission_name']} not found for menu item {item_data['name']}")

    # 4. Create role-menu item mappings for system roles
    # Get all system roles
    system_roles = session.execute(
        select(MasterRole).where(MasterRole.is_system_role == True)
    ).scalars().all()
    
    # Get all workspace roles that reference system roles
    workspace_roles = session.execute(
        select(WorkspaceRole).where(WorkspaceRole.is_system_role == True)
    ).scalars().all()
    
    for workspace_role in workspace_roles:
        # Platform admin gets all menu items
        if workspace_role.master_role_id and workspace_role.master_role.name == "platform_admin":
            for menu_item in menu_items.values():
                mapping = RoleMenuItemMapping(
                    workspace_role_id=workspace_role.id,
                    menu_item_id=menu_item.id,
                    is_visible=True,
                    is_enabled=True
                )
                session.add(mapping)
            print(f"Assigned all menu items to platform_admin role")
        
        # Consumer admin gets most items (excluding some admin items)
        elif workspace_role.master_role_id and workspace_role.master_role.name == "consumer_admin":
            # Consumer admin gets all items except maybe some sensitive ones
            for menu_item in menu_items.values():
                mapping = RoleMenuItemMapping(
                    workspace_role_id=workspace_role.id,
                    menu_item_id=menu_item.id,
                    is_visible=True,
                    is_enabled=True
                )
                session.add(mapping)
            print(f"Assigned menu items to consumer_admin role")
        
        # Workspace admin gets most items
        elif workspace_role.master_role_id and workspace_role.master_role.name == "workspace_admin":
            # Workspace admin gets most items
            for menu_item in menu_items.values():
                mapping = RoleMenuItemMapping(
                    workspace_role_id=workspace_role.id,
                    menu_item_id=menu_item.id,
                    is_visible=True,
                    is_enabled=True
                )
                session.add(mapping)
            print(f"Assigned menu items to workspace_admin role")
        
        # Workspace user gets limited items
        elif workspace_role.master_role_id and workspace_role.master_role.name == "workspace_user":
            # Workspace user gets limited access
            limited_items = ["view_dashboard", "view_agents", "view_templates"]
            for item_name in limited_items:
                if item_name in menu_items:
                    mapping = RoleMenuItemMapping(
                        workspace_role_id=workspace_role.id,
                        menu_item_id=menu_items[item_name].id,
                        is_visible=True,
                        is_enabled=True
                    )
                    session.add(mapping)
            print(f"Assigned limited menu items to workspace_user role")

    session.commit()
    print("Menu system seeded successfully!")


def main():
    """Main function to run the seeding."""
    # Use sync engine with psycopg2
    engine = create_engine(settings.database_url, echo=True)
    Session = sessionmaker(bind=engine)
    session = Session()
    
    try:
        seed_menu_system_sync(session)
    except Exception as e:
        print(f"Error seeding menu system: {e}")
        session.rollback()
        import traceback
        traceback.print_exc()
    finally:
        session.close()
        engine.dispose()


if __name__ == "__main__":
    print("Starting sync menu seeding...")
    main()
    print("Sync seeding completed!")