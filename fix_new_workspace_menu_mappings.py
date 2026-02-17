#!/usr/bin/env python3
"""
Fix menu mappings for existing workspaces that don't have them.
Run this script to add menu mappings to workspaces created before the menu system was properly integrated.
"""

import sys
import os

# Add the project root to Python path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from config import settings
from models.menu import MenuCategory, MenuItem, RoleMenuItemMapping
from models import MasterRole, WorkspaceRole, Workspace
import uuid


def fix_workspace_menu_mappings():
    """Fix menu mappings for all existing workspaces"""
    # Use sync engine with psycopg2
    engine = create_engine(settings.database_url, echo=True)
    Session = sessionmaker(bind=engine)
    session = Session()
    
    try:
        print("🔧 Fixing workspace menu mappings...")
        print("=" * 60)
        
        # Get all workspaces
        workspaces = session.execute(select(Workspace)).scalars().all()
        print(f"\n📋 Found {len(workspaces)} workspaces")
        
        # Get all menu items
        menu_items = session.execute(select(MenuItem)).scalars().all()
        print(f"📋 Found {len(menu_items)} menu items")
        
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
        
        total_mappings_created = 0
        
        # Process each workspace
        for workspace in workspaces:
            print(f"\n📍 Processing workspace: {workspace.name} ({workspace.slug})")
            
            # Get all workspace roles for this workspace
            workspace_roles = session.execute(
                select(WorkspaceRole)
                .where(WorkspaceRole.workspace_id == workspace.id)
            ).scalars().all()
            
            print(f"   🎭 Found {len(workspace_roles)} workspace roles")
            
            for workspace_role in workspace_roles:
                # Get the master role to determine permissions
                master_role = session.execute(
                    select(MasterRole).where(MasterRole.id == workspace_role.master_role_id)
                ).scalar_one_or_none()
                
                if not master_role:
                    print(f"   ⚠️  Warning: No master role found for workspace role {workspace_role.id}")
                    continue
                
                role_name = master_role.name
                print(f"   👤 Processing role: {role_name}")
                
                # Get existing mappings for this workspace role to avoid duplicates
                existing_mappings = session.execute(
                    select(RoleMenuItemMapping)
                    .where(RoleMenuItemMapping.workspace_role_id == workspace_role.id)
                ).scalars().all()
                
                if existing_mappings:
                    print(f"   ✅ Role {role_name} already has {len(existing_mappings)} mappings, skipping")
                    continue
                
                # Get the visibility rules for this role
                visible_items = role_visibility.get(role_name, [])
                
                # Create mappings for this workspace role
                mappings_created = 0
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
                        mappings_created += 1
                
                print(f"   ✅ Created {mappings_created} mappings for role '{role_name}'")
                total_mappings_created += mappings_created
        
        # Commit all changes
        session.commit()
        
        print(f"\n🎉 Successfully created {total_mappings_created} menu mappings!")
        print("✅ All workspaces now have proper menu access")
        
    except Exception as e:
        print(f"❌ Error fixing menu mappings: {e}")
        import traceback
        traceback.print_exc()
        session.rollback()
    finally:
        session.close()
        engine.dispose()


if __name__ == "__main__":
    print("Starting workspace menu mapping fix...")
    fix_workspace_menu_mappings()
    print("Fix completed!")