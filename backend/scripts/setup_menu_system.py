#!/usr/bin/env python3
"""
Automatic Menu System Setup
This script automatically sets up the menu system when the backend starts.
It creates tables, seeds data, and ensures the menu system is ready to use.
"""

import asyncio
import logging
import sys
import os

# Add the project root to Python path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from sqlalchemy import create_engine, text, select
from sqlalchemy.orm import sessionmaker
from backend.config import settings
from backend.models import MenuCategory, MenuItem, RoleMenuItemMapping, WorkspaceMenuConfig, Base, MasterRole, WorkspaceRole, User, MasterPermissionMenu

logger = logging.getLogger(__name__)

def setup_menu_system_sync():
    """Synchronous setup function that can be called from main.py"""
    try:
        # Use sync engine with psycopg2
        engine = create_engine(settings.database_url, echo=False)
        Session = sessionmaker(bind=engine)
        session = Session()
        
        try:
            # Check if menu tables exist
            inspector = engine.dialect.get_table_names(engine.connect())
            menu_tables = ['menu_categories', 'menu_items', 'role_menu_item_mapping', 'workspace_menu_config']
            tables_exist = all(table in inspector for table in menu_tables)
            
            if not tables_exist:
                logger.info("Creating menu system tables...")
                Base.metadata.create_all(engine)
                logger.info("✅ Menu system tables created successfully")
            else:
                logger.info("✅ Menu system tables already exist")
            
            # Check if we have menu categories
            categories = session.execute(select(MenuCategory)).scalars().all()
            if not categories:
                logger.info("Seeding menu system with default data...")
                _seed_menu_system(session)
                logger.info("✅ Menu system seeded successfully")
            else:
                logger.info("✅ Menu system already seeded")
                
            # Check if we have role mappings
            mappings = session.execute(select(RoleMenuItemMapping)).scalars().all()
            if not mappings:
                logger.info("Setting up role-menu mappings...")
                _setup_role_mappings(session)
                logger.info("✅ Role-menu mappings set up successfully")
            else:
                logger.info("✅ Role-menu mappings already exist")
                
            logger.info("🎉 Menu system setup completed successfully!")
            return True
            
        except Exception as e:
            logger.error(f"❌ Error setting up menu system: {e}")
            session.rollback()
            return False
        finally:
            session.close()
            engine.dispose()
            
    except Exception as e:
        logger.error(f"❌ Critical error in menu system setup: {e}")
        return False

def _seed_menu_system(session):
    """Seed the menu system with default categories and items"""
    import uuid
    
    # Menu categories
    categories_data = [
        {"name": "home", "display_name": "Home", "icon": "LayoutDashboard", "sort_order": 1},
        {"name": "studio", "display_name": "Studio", "icon": "BotIcon", "sort_order": 2},
        {"name": "developer", "display_name": "Developer", "icon": "Server", "sort_order": 3},
        {"name": "administration", "display_name": "Administration", "icon": "Building2", "sort_order": 4},
        {"name": "profile", "display_name": "Profile", "icon": "UserIcon", "sort_order": 5},
        {"name": "settings", "display_name": "Settings", "icon": "Settings", "sort_order": 6},
    ]
    
    categories = {}
    for cat_data in categories_data:
        category = MenuCategory(
            id=uuid.uuid4(),
            name=cat_data["name"],
            display_name=cat_data["display_name"],
            icon=cat_data["icon"],
            sort_order=cat_data["sort_order"],
            is_system_category=True,
            is_active=True
        )
        session.add(category)
        categories[cat_data["name"]] = category
        logger.info(f"Created category: {cat_data['display_name']}")
    
    session.flush()  # Get IDs for categories
    
    # Menu items
    items_data = [
        {
            "name": "view_dashboard", "display_name": "Dashboard", 
            "url_pattern": "/api/v1/dashboard", "route": "/dashboard", 
            "icon": "LayoutDashboard", "sort_order": 1, "category": "home"
        },
        {
            "name": "view_agents", "display_name": "Agents", 
            "url_pattern": "/api/v1/agents", "route": "/studio/agents", 
            "icon": "BotIcon", "sort_order": 1, "category": "studio"
        },
        {
            "name": "view_templates", "display_name": "Templates", 
            "url_pattern": "/api/v1/templates", "route": "/studio/templates", 
            "icon": "TemplateIcon", "sort_order": 2, "category": "studio"
        },
        {
            "name": "view_db_config", "display_name": "DB Config", 
            "url_pattern": "/api/v1/developer/db_config", "route": "/developer/db_config", 
            "icon": "MonitorCog", "sort_order": 1, "category": "developer"
        },
        {
            "name": "view_db_schema", "display_name": "DB Schema", 
            "url_pattern": "/api/v1/developer/db_schema", "route": "/developer/db_schema", 
            "icon": "Database", "sort_order": 2, "category": "developer"
        },
        {
            "name": "view_api_key", "display_name": "API Key", 
            "url_pattern": "/api/v1/developer/api_key", "route": "/developer/api_key", 
            "icon": "Key", "sort_order": 3, "category": "developer"
        },
        {
            "name": "view_administration", "display_name": "Administration", 
            "url_pattern": "/api/v1/administration", "route": "/administration", 
            "icon": "Building2", "sort_order": 1, "category": "administration"
        },
        {
            "name": "view_workspaces", "display_name": "Workspaces", 
            "url_pattern": "/api/v1/administration/workspaces", "route": "/administration/workspaces", 
            "icon": "Building", "sort_order": 2, "category": "administration"
        },
        {
            "name": "view_users", "display_name": "Users", 
            "url_pattern": "/api/v1/administration/users", "route": "/administration/users", 
            "icon": "Users", "sort_order": 3, "category": "administration"
        },
        {
            "name": "view_profile", "display_name": "View Profile", 
            "url_pattern": "/api/v1/profile/view", "route": "/profile/view", 
            "icon": "UserIcon", "sort_order": 1, "category": "profile"
        },
        {
            "name": "manage_theme", "display_name": "Theme", 
            "url_pattern": "/api/v1/profile/theme", "route": "/profile/theme", 
            "icon": "Palette", "sort_order": 2, "category": "profile"
        },
        {
            "name": "view_settings", "display_name": "Settings", 
            "url_pattern": "/api/v1/settings", "route": "/settings", 
            "icon": "Settings", "sort_order": 1, "category": "settings"
        },
        {
            "name": "manage_account", "display_name": "Account Settings", 
            "url_pattern": "/api/v1/settings/account", "route": "/settings/account", 
            "icon": "User", "sort_order": 2, "category": "settings"
        },
        {
            "name": "manage_security", "display_name": "Security Settings", 
            "url_pattern": "/api/v1/settings/security", "route": "/settings/security", 
            "icon": "Shield", "sort_order": 3, "category": "settings"
        },
        {
            "name": "manage_notifications", "display_name": "Notification Settings", 
            "url_pattern": "/api/v1/settings/notifications", "route": "/settings/notifications", 
            "icon": "Bell", "sort_order": 4, "category": "settings"
        },
        {
            "name": "manage_preferences", "display_name": "Preference Settings", 
            "url_pattern": "/api/v1/settings/preferences", "route": "/settings/preferences", 
            "icon": "SlidersHorizontal", "sort_order": 5, "category": "settings"
        },
    ]
    
    items = {}
    for item_data in items_data:
        item = MenuItem(
            id=uuid.uuid4(),
            category_id=categories[item_data["category"]].id,
            name=item_data["name"],
            display_name=item_data["display_name"],
            url_pattern=item_data["url_pattern"],
            route=item_data["route"],
            icon=item_data["icon"],
            sort_order=item_data["sort_order"],
            is_menu_item=True,
            is_active=True
        )
        session.add(item)
        items[item_data["name"]] = item
        logger.info(f"Created menu item: {item_data['display_name']}")
    
    session.commit()

def _setup_role_mappings(session):
    """Set up role-menu mappings for all system roles and existing workspaces"""
    import uuid
    
    # Get all system master roles
    master_roles = session.execute(
        select(MasterRole).where(MasterRole.is_system_role == True)
    ).scalars().all()
    
    # Get all menu items
    menu_items = session.execute(select(MenuItem)).scalars().all()
    
    # Role visibility rules
    role_visibility = {
        "platform_admin": ["*"],  # All items
        "consumer_admin": [
            "view_dashboard", "view_agents", "view_templates", 
            "view_db_config", "view_db_schema", "view_api_key",
            "view_administration", "view_workspaces", "view_users",
            "view_profile", "manage_theme"
        ],
        "workspace_admin": [
            "view_dashboard", "view_agents", "view_templates", 
            "view_db_config", "view_db_schema", "view_api_key",
            "view_users", "view_profile"
        ],
        "workspace_user": [
            "view_dashboard", "view_agents", "view_profile"
        ]
    }
    
    for master_role in master_roles:
        role_name = master_role.name
        visible_items = role_visibility.get(role_name, [])
        
        # Get workspace roles for this master role (across all workspaces)
        workspace_roles = session.execute(
            select(WorkspaceRole).where(WorkspaceRole.master_role_id == master_role.id)
        ).scalars().all()
        
        for workspace_role in workspace_roles:
            for menu_item in menu_items:
                is_visible = False
                is_enabled = False
                
                if "*" in visible_items:
                    # Platform admin sees all items
                    is_visible = True
                    is_enabled = True
                elif menu_item.name in visible_items:
                    # Role-specific visibility
                    is_visible = True
                    is_enabled = True
                
                if is_visible or is_enabled:
                    mapping = RoleMenuItemMapping(
                        id=uuid.uuid4(),
                        workspace_role_id=workspace_role.id,
                        menu_item_id=menu_item.id,
                        is_visible=is_visible,
                        is_enabled=is_enabled
                    )
                    session.add(mapping)
    
    session.commit()
    logger.info(f"Set up role mappings for {len(master_roles)} master roles and {len(workspace_roles)} workspace roles")


def _setup_new_workspace_roles(session, workspace_id):
    """Set up role-menu mappings for a specific workspace when it's created"""
    import uuid
    
    # Get all system master roles
    master_roles = session.execute(
        select(MasterRole).where(MasterRole.is_system_role == True)
    ).scalars().all()
    
    # Get all menu items
    menu_items = session.execute(select(MenuItem)).scalars().all()
    
    # Role visibility rules
    role_visibility = {
        "platform_admin": ["*"],  # All items
        "consumer_admin": [
            "view_dashboard", "view_agents", "view_templates", 
            "view_db_config", "view_db_schema", "view_api_key",
            "view_administration", "view_workspaces", "view_users",
            "view_profile", "manage_theme"
        ],
        "workspace_admin": [
            "view_dashboard", "view_agents", "view_templates", 
            "view_db_config", "view_db_schema", "view_api_key",
            "view_users", "view_profile"
        ],
        "workspace_user": [
            "view_dashboard", "view_agents", "view_profile"
        ]
    }
    
    for master_role in master_roles:
        role_name = master_role.name
        visible_items = role_visibility.get(role_name, [])
        
        # Get workspace roles for this specific workspace and master role
        workspace_roles = session.execute(
            select(WorkspaceRole).where(
                WorkspaceRole.workspace_id == workspace_id,
                WorkspaceRole.master_role_id == master_role.id
            )
        ).scalars().all()
        
        for workspace_role in workspace_roles:
            for menu_item in menu_items:
                is_visible = False
                is_enabled = False
                
                if "*" in visible_items:
                    # Platform admin sees all items
                    is_visible = True
                    is_enabled = True
                elif menu_item.name in visible_items:
                    # Role-specific visibility
                    is_visible = True
                    is_enabled = True
                
                if is_visible or is_enabled:
                    mapping = RoleMenuItemMapping(
                        id=uuid.uuid4(),
                        workspace_role_id=workspace_role.id,
                        menu_item_id=menu_item.id,
                        is_visible=is_visible,
                        is_enabled=is_enabled
                    )
                    session.add(mapping)
    
    session.commit()
    logger.info(f"Set up role mappings for workspace {workspace_id}")

if __name__ == "__main__":
    print("Setting up menu system...")
    success = setup_menu_system_sync()
    if success:
        print("✅ Menu system setup completed successfully!")
    else:
        print("❌ Menu system setup failed!")
        exit(1)