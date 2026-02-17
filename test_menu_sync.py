#!/usr/bin/env python3
"""
Sync test script to verify the menu migration works correctly.
Run this after running migrate_menu.py to test the implementation.
"""

import sys
import os

# Add the project root to Python path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from sqlalchemy import create_engine, text, select
from sqlalchemy.orm import sessionmaker
from config import settings
from models.menu import MenuCategory, MenuItem, RoleMenuItemMapping, WorkspaceMenuConfig


def test_menu_system_sync():
    """Test the menu system implementation (sync version)."""
    # Use sync engine with psycopg2
    engine = create_engine(settings.database_url, echo=True)
    Session = sessionmaker(bind=engine)
    session = Session()
    
    try:
        print("Testing menu system...")
        
        # Test 1: Check if menu tables exist and have data
        # Check menu categories
        categories = session.execute(select(MenuCategory)).scalars().all()
        print(f"✅ Found {len(categories)} menu categories")
        
        # Check menu items
        items = session.execute(select(MenuItem)).scalars().all()
        print(f"✅ Found {len(items)} menu items")
        
        # Check role mappings
        mappings = session.execute(select(RoleMenuItemMapping)).scalars().all()
        print(f"✅ Found {len(mappings)} role-menu mappings")
        
        # Test 2: Check if we can get menu for a user
        # This simulates what the middleware does
        print("\nTesting menu retrieval logic...")
        
        # Get a sample user (if exists)
        users = session.execute(text("SELECT id, workspace_id FROM users LIMIT 1")).fetchall()
        
        if users:
            user_id = users[0][0]
            workspace_id = users[0][1]
            print(f"✅ Found user {user_id} in workspace {workspace_id}")
            
            # Test the menu query logic
            query = text("""
            SELECT DISTINCT mi.*
            FROM menu_items mi
            JOIN role_menu_item_mapping rmm ON mi.id = rmm.menu_item_id
            JOIN workspace_roles wr ON rmm.workspace_role_id = wr.id
            JOIN users u ON wr.workspace_id = u.workspace_id
            WHERE u.id = :user_id AND rmm.is_visible = true
            ORDER BY mi.sort_order
            """)
            
            menu_items = session.execute(query, {"user_id": user_id}).fetchall()
            print(f"✅ Retrieved {len(menu_items)} menu items for user")
        else:
            print("⚠️  No users found - this is expected for a fresh database")

    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
    finally:
        session.close()
        engine.dispose()


if __name__ == "__main__":
    print("Starting sync menu test...")
    test_menu_system_sync()
    print("Sync test completed!")