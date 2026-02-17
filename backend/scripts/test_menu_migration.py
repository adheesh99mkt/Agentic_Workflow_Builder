#!/usr/bin/env python3
"""
Test script to verify the menu migration works correctly.
Run this after running migrate_menu.py to test the implementation.
"""

import sys
import os
import asyncio

# Add the project root to Python path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from config import settings
from models import Base, User, Workspace, WorkspaceRole, MasterRole
from models.menu import MenuCategory, MenuItem, RoleMenuItemMapping, WorkspaceMenuConfig


async def test_menu_system():
    """Test the menu system implementation."""
    engine = create_async_engine(settings.database_url)
    
    try:
        async with AsyncSession(engine) as db:
            # Test 1: Check if menu tables exist and have data
            print("Testing menu system...")
            
            # Check menu categories
            categories = await db.execute("SELECT * FROM menu_categories")
            categories = categories.fetchall()
            print(f"✅ Found {len(categories)} menu categories")
            
            # Check menu items
            items = await db.execute("SELECT * FROM menu_items")
            items = items.fetchall()
            print(f"✅ Found {len(items)} menu items")
            
            # Check role mappings
            mappings = await db.execute("SELECT * FROM role_menu_item_mapping")
            mappings = mappings.fetchall()
            print(f"✅ Found {len(mappings)} role-menu mappings")
            
            # Test 2: Check if we can get menu for a user
            # This simulates what the middleware does
            print("\nTesting menu retrieval logic...")
            
            # Get a sample user (if exists)
            users = await db.execute("SELECT id, workspace_id FROM users LIMIT 1")
            users = users.fetchall()
            
            if users:
                user_id = users[0][0]
                workspace_id = users[0][1]
                print(f"✅ Found user {user_id} in workspace {workspace_id}")
                
                # Test the menu query logic
                query = """
                SELECT DISTINCT mi.*
                FROM menu_items mi
                JOIN role_menu_item_mapping rmm ON mi.id = rmm.menu_item_id
                JOIN workspace_roles wr ON rmm.workspace_role_id = wr.id
                JOIN users u ON wr.workspace_id = u.workspace_id
                WHERE u.id = :user_id AND rmm.is_visible = true
                ORDER BY mi.sort_order
                """
                
                menu_items = await db.execute(query, {"user_id": user_id})
                menu_items = menu_items.fetchall()
                print(f"✅ Retrieved {len(menu_items)} menu items for user")
            else:
                print("⚠️  No users found - this is expected for a fresh database")
            
            print("\n🎉 Menu system test completed successfully!")
            print("You can now run your backend and test the menu endpoints:")
            print("- GET /api/v1/users/me/menu (nested structure)")
            print("- GET /api/v1/users/me (flat structure with menu_items)")
            
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(test_menu_system())