#!/usr/bin/env python3
"""
Profile Menu Cleanup Script
This script cleans up duplicate profile menu items and restructures the menu system
to have a single "View/Edit Profile" item in the Settings category.
"""

import asyncio
import logging
import sys
import os
from uuid import UUID

# Add the project root to Python path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from sqlalchemy import create_engine, text, select, delete
from sqlalchemy.orm import sessionmaker
from config import settings
from models.menu import MenuCategory, MenuItem, RoleMenuItemMapping

logger = logging.getLogger(__name__)

def cleanup_profile_menu_sync():
    """Synchronous cleanup function"""
    try:
        # Use sync engine
        engine = create_engine(settings.database_url, echo=False)
        Session = sessionmaker(bind=engine)
        session = Session()
        
        try:
            logger.info("Starting profile menu cleanup...")
            
            # 1. Find the Settings category
            settings_category = session.execute(
                select(MenuCategory).where(MenuCategory.name == "settings")
            ).scalar_one_or_none()
            
            if not settings_category:
                logger.error("Settings category not found!")
                return False
            
            logger.info(f"Found Settings category: {settings_category.display_name}")
            
            # 2. Find all profile-related menu items in Settings category
            profile_items = session.execute(
                select(MenuItem).where(
                    MenuItem.category_id == settings_category.id,
                    MenuItem.name.in_(["profile", "view_profile"])
                )
            ).scalars().all()
            
            logger.info(f"Found {len(profile_items)} profile-related items")
            
            # 3. If we have both items, remove the duplicate and keep only one
            if len(profile_items) > 1:
                # Keep the one with better name/display_name
                items_to_delete = []
                item_to_keep = None
                
                for item in profile_items:
                    if item.name == "view_profile":
                        # Prefer view_profile as it's more descriptive
                        if item_to_keep:
                            items_to_delete.append(item_to_keep)
                        item_to_keep = item
                    else:
                        # This is the 'profile' item - mark for deletion
                        items_to_delete.append(item)
                
                # Delete duplicate items and their mappings
                for item in items_to_delete:
                    logger.info(f"Removing duplicate menu item: {item.name} ({item.display_name})")
                    
                    # Remove role mappings first
                    session.execute(
                        delete(RoleMenuItemMapping).where(
                            RoleMenuItemMapping.menu_item_id == item.id
                        )
                    )
                    
                    # Remove the menu item
                    session.delete(item)
                
                session.commit()
                logger.info(f"Removed {len(items_to_delete)} duplicate profile items")
            
            # 4. Update the remaining profile item to have better display name
            remaining_profile_item = session.execute(
                select(MenuItem).where(
                    MenuItem.category_id == settings_category.id,
                    MenuItem.name.in_(["profile", "view_profile"])
                )
            ).scalar_one_or_none()
            
            if remaining_profile_item:
                # Update to "View/Edit Profile" 
                old_name = remaining_profile_item.display_name
                remaining_profile_item.display_name = "View/Edit Profile"
                remaining_profile_item.name = "view_edit_profile"  # Consistent naming
                session.commit()
                logger.info(f"Updated profile item from '{old_name}' to 'View/Edit Profile'")
            
            # 5. Verify the final state
            final_items = session.execute(
                select(MenuItem).where(
                    MenuItem.category_id == settings_category.id
                )
            ).scalars().all()
            
            profile_items_final = [item for item in final_items if "profile" in item.name.lower()]
            logger.info(f"Final profile items in Settings: {len(profile_items_final)}")
            
            for item in profile_items_final:
                logger.info(f"  - {item.name}: {item.display_name} -> {item.route}")
            
            logger.info("✅ Profile menu cleanup completed successfully!")
            return True
            
        except Exception as e:
            logger.error(f"❌ Error during cleanup: {e}")
            session.rollback()
            return False
        finally:
            session.close()
            engine.dispose()
            
    except Exception as e:
        logger.error(f"❌ Critical error: {e}")
        return False

def verify_menu_structure():
    """Verify the current menu structure"""
    engine = create_engine(settings.database_url, echo=False)
    
    with engine.connect() as conn:
        print("\n=== MENU STRUCTURE VERIFICATION ===")
        
        # Check Settings category
        result = conn.execute(text("""
            SELECT id, name, display_name FROM menu_categories WHERE name = 'settings'
        """))
        settings_cat = result.fetchone()
        
        if settings_cat:
            print(f"Settings Category: {settings_cat[2]} (ID: {settings_cat[0]})")
            
            # Check profile items in Settings
            result = conn.execute(text("""
                SELECT name, display_name, route FROM menu_items 
                WHERE category_id = :cat_id AND (name LIKE '%profile%' OR display_name LIKE '%Profile%')
                ORDER BY sort_order
            """), {"cat_id": settings_cat[0]})
            
            profile_items = result.fetchall()
            print(f"Profile items in Settings: {len(profile_items)}")
            
            for item in profile_items:
                print(f"  - {item[0]}: {item[1]} -> {item[2]}")
        else:
            print("Settings category not found!")
        
        # Check total menu items count
        result = conn.execute(text("SELECT COUNT(*) FROM menu_items"))
        total_items = result.fetchone()[0]
        print(f"Total menu items: {total_items}")
        
    engine.dispose()

if __name__ == "__main__":
    print("Profile Menu Cleanup Script")
    print("=" * 40)
    
    # Verify current state
    print("Current state:")
    verify_menu_structure()
    
    # Perform cleanup
    print("\nPerforming cleanup...")
    success = cleanup_profile_menu_sync()
    
    if success:
        print("\nAfter cleanup:")
        verify_menu_structure()
        print("\n✅ Cleanup completed successfully!")
    else:
        print("\n❌ Cleanup failed!")
        exit(1)