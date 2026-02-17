#!/usr/bin/env python3
"""
Test script to verify the menu structure and profile functionality
"""

import os
import sys

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

from sqlalchemy import create_engine, text
from config import settings

def test_menu_structure():
    """Test the current menu structure"""
    engine = create_engine(settings.database_url)
    
    with engine.connect() as conn:
        print("=== MENU STRUCTURE TEST ===")
        
        # Check Settings category
        result = conn.execute(text("""
            SELECT id, name, display_name FROM menu_categories WHERE name = 'settings'
        """))
        settings_cat = result.fetchone()
        
        if not settings_cat:
            print("❌ Settings category not found!")
            return False
            
        print(f"✅ Settings Category: {settings_cat[2]} (ID: {settings_cat[0]})")
        
        # Check profile items in Settings
        result = conn.execute(text("""
            SELECT name, display_name, route, icon FROM menu_items 
            WHERE category_id = :cat_id AND name LIKE '%profile%'
            ORDER BY sort_order
        """), {"cat_id": settings_cat[0]})
        
        profile_items = result.fetchall()
        print(f"✅ Profile items in Settings: {len(profile_items)}")
        
        for item in profile_items:
            print(f"  - {item[0]}: {item[1]} -> {item[2]} (Icon: {item[3]})")
            
        if len(profile_items) == 1:
            print("✅ SUCCESS: Only one profile item exists as expected")
            return True
        else:
            print(f"❌ ISSUE: Found {len(profile_items)} profile items, expected 1")
            return False

def test_role_mappings():
    """Test that role mappings exist for profile items"""
    engine = create_engine(settings.database_url)
    
    with engine.connect() as conn:
        print("\n=== ROLE MAPPINGS TEST ===")
        
        # Check if role mappings exist for profile items
        result = conn.execute(text("""
            SELECT COUNT(*) FROM role_menu_item_mapping r
            JOIN menu_items m ON r.menu_item_id = m.id
            WHERE m.name LIKE '%profile%'
        """))
        
        mapping_count = result.fetchone()[0]
        print(f"✅ Profile role mappings: {mapping_count}")
        
        if mapping_count > 0:
            print("✅ SUCCESS: Profile items have role mappings")
            return True
        else:
            print("❌ ISSUE: No role mappings found for profile items")
            return False

def test_user_access():
    """Test that users can access profile items"""
    engine = create_engine(settings.database_url)
    
    with engine.connect() as conn:
        print("\n=== USER ACCESS TEST ===")
        
        # Check a sample user's menu access
        result = conn.execute(text("""
            SELECT u.email, COUNT(mi.id) as menu_items
            FROM users u
            JOIN workspace_roles wr ON u.workspace_role_id = wr.id
            JOIN role_menu_item_mapping r ON wr.id = r.workspace_role_id
            JOIN menu_items mi ON r.menu_item_id = mi.id
            WHERE mi.name LIKE '%profile%'
            GROUP BY u.id, u.email
            LIMIT 5
        """))
        
        users_with_profile = result.fetchall()
        
        if users_with_profile:
            print("✅ Users with profile access:")
            for user in users_with_profile:
                print(f"  - {user[0]}: {user[1]} profile menu items")
            return True
        else:
            print("❌ No users found with profile access")
            return False

if __name__ == "__main__":
    print("Testing Profile Menu Implementation")
    print("=" * 50)
    
    tests = [
        test_menu_structure,
        test_role_mappings,
        test_user_access
    ]
    
    results = []
    for test in tests:
        try:
            result = test()
            results.append(result)
        except Exception as e:
            print(f"❌ Test failed with error: {e}")
            results.append(False)
    
    print("\n" + "=" * 50)
    print("TEST SUMMARY:")
    print(f"Passed: {sum(results)}/{len(results)}")
    
    if all(results):
        print("🎉 ALL TESTS PASSED - Implementation is working correctly!")
    else:
        print("❌ Some tests failed - Please check the implementation")