#!/usr/bin/env python3
"""
Check menu items for a specific workspace user
"""

import sys
import os

# Add the project root to Python path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from config import settings
from models.menu import MenuCategory, MenuItem, RoleMenuItemMapping
from models import MasterRole, WorkspaceRole, User, Workspace
import uuid


def check_user_menu_access():
    """Check menu access for users"""
    # Use sync engine with psycopg2
    engine = create_engine(settings.database_url, echo=False)
    Session = sessionmaker(bind=engine)
    session = Session()
    
    try:
        print("🔍 Checking user menu access...")
        print("=" * 60)
        
        # Get all workspaces
        workspaces = session.execute(select(Workspace)).scalars().all()
        print(f"\n📋 Found {len(workspaces)} workspaces")
        
        for workspace in workspaces:
            print(f"\n📍 Workspace: {workspace.name} ({workspace.slug})")
            
            # Get workspace roles for this workspace
            workspace_roles = session.execute(
                select(WorkspaceRole)
                .where(WorkspaceRole.workspace_id == workspace.id)
            ).scalars().all()
            
            for workspace_role in workspace_roles:
                # Get the master role name
                master_role = session.execute(
                    select(MasterRole).where(MasterRole.id == workspace_role.master_role_id)
                ).scalar_one_or_none()
                
                if master_role:
                    role_name = master_role.name
                    print(f"   👤 Role: {role_name}")
                    
                    # Count menu mappings for this role
                    mappings = session.execute(
                        select(RoleMenuItemMapping)
                        .where(RoleMenuItemMapping.workspace_role_id == workspace_role.id)
                    ).scalars().all()
                    
                    print(f"      📊 Menu mappings: {len(mappings)}")
                    
                    if mappings:
                        # Get menu items for display
                        for mapping in mappings[:5]:  # Show first 5 for brevity
                            menu_item = session.execute(
                                select(MenuItem).where(MenuItem.id == mapping.menu_item_id)
                            ).scalar_one_or_none()
                            
                            if menu_item:
                                print(f"         • {menu_item.display_name} (visible: {mapping.is_visible}, enabled: {mapping.is_enabled})")
                        
                        if len(mappings) > 5:
                            print(f"         ... and {len(mappings) - 5} more")
    
    except Exception as e:
        print(f"❌ Error checking menu access: {e}")
        import traceback
        traceback.print_exc()
    finally:
        session.close()
        engine.dispose()


if __name__ == "__main__":
    check_user_menu_access()