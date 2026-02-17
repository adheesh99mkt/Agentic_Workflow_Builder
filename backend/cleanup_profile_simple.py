#!/usr/bin/env python3
"""
Simple Profile Menu Cleanup Script
"""

import os
import sys

# Add current directory to path
sys.path.insert(0, os.getcwd())

from sqlalchemy import create_engine, text
from config import settings

def cleanup_profile_menu():
    """Clean up duplicate profile menu items"""
    engine = create_engine(settings.database_url, echo=False)
    
    with engine.connect() as conn:
        # Start transaction
        trans = conn.begin()
        
        try:
            print("Starting profile menu cleanup...")
            
            # Find Settings category
            result = conn.execute(text("""
                SELECT id FROM menu_categories WHERE name = 'settings'
            """))
            settings_cat = result.fetchone()
            
            if not settings_cat:
                print("Settings category not found!")
                return False
            
            settings_cat_id = settings_cat[0]
            print(f"Found Settings category ID: {settings_cat_id}")
            
            # Find profile items
            result = conn.execute(text("""
                SELECT id, name, display_name FROM menu_items 
                WHERE category_id = :cat_id AND name IN ('profile', 'view_profile')
            """), {"cat_id": settings_cat_id})
            
            profile_items = result.fetchall()
            print(f"Found {len(profile_items)} profile items")
            
            # If we have duplicates, remove one
            if len(profile_items) > 1:
                # Keep view_profile, remove profile
                profile_id = None
                view_profile_id = None
                
                for item in profile_items:
                    if item[1] == 'profile':
                        profile_id = item[0]
                    elif item[1] == 'view_profile':
                        view_profile_id = item[0]
                
                if profile_id:
                    print(f"Removing duplicate profile item (ID: {profile_id})")
                    # Remove role mappings
                    conn.execute(text("""
                        DELETE FROM role_menu_item_mapping WHERE menu_item_id = :item_id
                    """), {"item_id": profile_id})
                    
                    # Remove menu item
                    conn.execute(text("""
                        DELETE FROM menu_items WHERE id = :item_id
                    """), {"item_id": profile_id})
                
                # Update the remaining item
                if view_profile_id:
                    print(f"Updating view_profile item to View/Edit Profile")
                    conn.execute(text("""
                        UPDATE menu_items 
                        SET display_name = 'View/Edit Profile', name = 'view_edit_profile'
                        WHERE id = :item_id
                    """), {"item_id": view_profile_id})
            
            trans.commit()
            print("✅ Cleanup completed successfully!")
            
            # Verify final state
            result = conn.execute(text("""
                SELECT name, display_name, route FROM menu_items 
                WHERE category_id = :cat_id AND name LIKE '%profile%'
                ORDER BY sort_order
            """), {"cat_id": settings_cat_id})
            
            final_items = result.fetchall()
            print(f"\nFinal profile items in Settings:")
            for item in final_items:
                print(f"  - {item[0]}: {item[1]} -> {item[2]}")
            
            return True
            
        except Exception as e:
            trans.rollback()
            print(f"❌ Error: {e}")
            return False
        finally:
            engine.dispose()

if __name__ == "__main__":
    success = cleanup_profile_menu()
    if not success:
        exit(1)