#!/usr/bin/env python3
"""
Update menu structure to match exact requirements:
- Home -> Dashboard (all roles)
- Studio -> Agents, Templates (all roles)
- Developer -> DB Config, DB Schema, API Key (platform_admin + consumer_admin)
- Administration -> Consumers, Workspaces, Users (different permissions per item)
- Profile -> View Profile, Theme (all roles / platform_admin + consumer_admin)

NOTE: Only creates mappings for the primary/global workspace roles to avoid duplicates.
"""

import sys
import os

project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from sqlalchemy import create_engine, text, select
from sqlalchemy.orm import sessionmaker
from config import settings
from models.menu import MenuCategory, MenuItem, RoleMenuItemMapping
from models import WorkspaceRole, MasterRole


def update_menu_structure(session):
    """Update menu structure to match exact requirements."""
    
    # 1. Clear existing menu items and mappings
    session.execute(text("DELETE FROM role_menu_item_mapping"))
    session.execute(text("DELETE FROM menu_items"))
    session.execute(text("DELETE FROM menu_categories"))
    session.commit()
    print("Cleared existing menu data")
    
    # 2. Create menu categories
    categories_data = [
        {"name": "home", "display_name": "Home", "icon": "LayoutDashboard", "sort_order": 1},
        {"name": "studio", "display_name": "Studio", "icon": "Bot", "sort_order": 2},
        {"name": "developer", "display_name": "Developer", "icon": "Code", "sort_order": 3},
        {"name": "administration", "display_name": "Administration", "icon": "Settings", "sort_order": 4},
        {"name": "profile", "display_name": "Profile", "icon": "User", "sort_order": 5},
    ]
    
    categories = {}
    for cat_data in categories_data:
        category = MenuCategory(
            name=cat_data["name"],
            display_name=cat_data["display_name"],
            icon=cat_data["icon"],
            sort_order=cat_data["sort_order"],
            is_system_category=True,
            is_active=True
        )
        session.add(category)
        session.flush()
        categories[cat_data["name"]] = category
        print(f"Created category: {cat_data['display_name']}")
    
    # 3. Create menu items with exact routes and permissions
    menu_items_data = [
        # Home category - all roles
        {
            "category_name": "home",
            "name": "view_dashboard",
            "display_name": "Dashboard",
            "url_pattern": "/api/v1/dashboard",
            "route": "/home/dashboard",
            "icon": "LayoutDashboard",
            "sort_order": 1,
            "allowed_roles": ["platform_admin", "consumer_admin", "workspace_admin", "workspace_user"]
        },
        
        # Studio category - all roles
        {
            "category_name": "studio",
            "name": "view_agents",
            "display_name": "Agents",
            "url_pattern": "/api/v1/agents",
            "route": "/studio/agents",
            "icon": "Bot",
            "sort_order": 1,
            "allowed_roles": ["platform_admin", "consumer_admin", "workspace_admin", "workspace_user"]
        },
        {
            "category_name": "studio",
            "name": "view_templates",
            "display_name": "Templates",
            "url_pattern": "/api/v1/templates",
            "route": "/studio/templates",
            "icon": "FileText",
            "sort_order": 2,
            "allowed_roles": ["platform_admin", "consumer_admin", "workspace_admin", "workspace_user"]
        },
        
        # Developer category - platform_admin + consumer_admin
        {
            "category_name": "developer",
            "name": "view_db_config",
            "display_name": "DB Config",
            "url_pattern": "/api/v1/developer/db_config",
            "route": "/developer/db_config",
            "icon": "Database",
            "sort_order": 1,
            "allowed_roles": ["platform_admin", "consumer_admin"]
        },
        {
            "category_name": "developer",
            "name": "view_db_schema",
            "display_name": "DB Schema",
            "url_pattern": "/api/v1/developer/db_schema",
            "route": "/developer/db_schema",
            "icon": "Table",
            "sort_order": 2,
            "allowed_roles": ["platform_admin", "consumer_admin"]
        },
        {
            "category_name": "developer",
            "name": "view_api_key",
            "display_name": "API Key",
            "url_pattern": "/api/v1/developer/api_key",
            "route": "/developer/api_key",
            "icon": "Key",
            "sort_order": 3,
            "allowed_roles": ["platform_admin", "consumer_admin"]
        },
        
        # Administration category
        {
            "category_name": "administration",
            "name": "view_consumers",
            "display_name": "Consumers",
            "url_pattern": "/api/v1/administration/consumers",
            "route": "/administration/consumers",
            "icon": "Users",
            "sort_order": 1,
            "allowed_roles": ["platform_admin"]
        },
        {
            "category_name": "administration",
            "name": "view_workspaces",
            "display_name": "Workspaces",
            "url_pattern": "/api/v1/administration/workspaces",
            "route": "/administration/workspaces",
            "icon": "Building",
            "sort_order": 2,
            "allowed_roles": ["platform_admin", "consumer_admin", "workspace_admin"]
        },
        {
            "category_name": "administration",
            "name": "view_users",
            "display_name": "Users",
            "url_pattern": "/api/v1/administration/users",
            "route": "/administration/users",
            "icon": "UserCheck",
            "sort_order": 3,
            "allowed_roles": ["platform_admin", "consumer_admin", "workspace_admin"]
        },
        
        # Profile category
        {
            "category_name": "profile",
            "name": "view_profile",
            "display_name": "View Profile",
            "url_pattern": "/api/v1/profile/view",
            "route": "/profile/view",
            "icon": "User",
            "sort_order": 1,
            "allowed_roles": ["platform_admin", "consumer_admin", "workspace_admin", "workspace_user"]
        },
        {
            "category_name": "profile",
            "name": "manage_theme",
            "display_name": "Theme",
            "url_pattern": "/api/v1/profile/theme",
            "route": "/profile/theme",
            "icon": "Palette",
            "sort_order": 2,
            "allowed_roles": ["platform_admin", "consumer_admin"]
        },
    ]
    
    menu_items = {}
    for item_data in menu_items_data:
        category = categories[item_data["category_name"]]
        
        menu_item = MenuItem(
            category_id=category.id,
            name=item_data["name"],
            display_name=item_data["display_name"],
            url_pattern=item_data["url_pattern"],
            route=item_data["route"],
            icon=item_data["icon"],
            sort_order=item_data["sort_order"],
            is_menu_item=True,
            is_active=True,
            parent_id=None
        )
        session.add(menu_item)
        session.flush()
        menu_items[item_data["name"]] = {
            "id": menu_item.id,
            "allowed_roles": item_data["allowed_roles"]
        }
        print(f"Created menu item: {item_data['display_name']} -> {item_data['route']}")
    
    # 4. Get UNIQUE master roles and create mappings (one per role, not per workspace)
    # This avoids duplicates when there are multiple workspaces
    master_roles = session.execute(
        select(MasterRole).where(MasterRole.is_system_role == True)
    ).scalars().all()
    
    mappings_created = 0
    for master_role in master_roles:
        role_name = master_role.name
        
        # Get the primary workspace role for this master role (first one found)
        workspace_role = session.execute(
            select(WorkspaceRole).where(
                WorkspaceRole.master_role_id == master_role.id,
                WorkspaceRole.is_system_role == True
            )
        ).scalars().first()
        
        if not workspace_role:
            print(f"Warning: No workspace role found for {role_name}")
            continue
        
        # Create mappings based on allowed_roles for each menu item
        for item_name, item_info in menu_items.items():
            if role_name in item_info["allowed_roles"]:
                # Check if mapping already exists to avoid duplicates
                existing = session.execute(
                    select(RoleMenuItemMapping).where(
                        RoleMenuItemMapping.workspace_role_id == workspace_role.id,
                        RoleMenuItemMapping.menu_item_id == item_info["id"]
                    )
                ).scalars().first()
                
                if not existing:
                    mapping = RoleMenuItemMapping(
                        workspace_role_id=workspace_role.id,
                        menu_item_id=item_info["id"],
                        is_visible=True,
                        is_enabled=True
                    )
                    session.add(mapping)
                    mappings_created += 1
    
    session.commit()
    print(f"\nCreated {mappings_created} role-menu mappings")
    
    # 5. Summary by role (using master roles, not workspace roles)
    print("\nMenu items per master role:")
    for role_name in ["platform_admin", "consumer_admin", "workspace_admin", "workspace_user"]:
        count = sum(1 for item_name, item_info in menu_items.items() if role_name in item_info["allowed_roles"])
        print(f"  {role_name}: {count} menu items")
    
    print("\nMenu structure updated successfully!")


def main():
    """Main function."""
    engine = create_engine(settings.database_url, echo=False)
    Session = sessionmaker(bind=engine)
    session = Session()
    
    try:
        update_menu_structure(session)
    except Exception as e:
        print(f"Error: {e}")
        session.rollback()
        import traceback
        traceback.print_exc()
    finally:
        session.close()
        engine.dispose()


if __name__ == "__main__":
    main()
