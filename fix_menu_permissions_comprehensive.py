"""
Comprehensive Menu Permission Fix
This script corrects all menu permission URL patterns to match actual API endpoints
and ensures consistent menu logic across the entire system.
"""

import asyncio
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from backend.database import AsyncSessionLocal
from backend.models import MasterPermissionMenu, MenuItem

# Correct URL mappings based on actual API structure
CORRECT_URL_MAPPINGS = {
    # Administration routes
    "view_administration": "/api/v1/administration",
    "view_users": "/api/v1/administration/users",
    "view_workspaces": "/api/v1/administration/workspaces",
    "view_roles": "/api/v1/administration/roles",
    "view_consumers": "/api/v1/administration/consumers",
    "view_invitations": "/api/v1/administration/invitations",
    "view_platform_admin": "/api/v1/platform",
    
    # Onboarding (special case - needs /onboarding prefix)
    "signup": "/api/v1/administration/onboarding/signup",
    
    # Studio routes (root level, no /studio prefix)
    "view_agents": "/api/v1/agents",
    "view_templates": "/api/v1/templates",
    "view_executions": "/api/v1/executions",
    "view_sessions": "/api/v1/sessions",
    "view_builders": "/api/v1/studio/builders",
    
    # Developer routes
    "view_developer": "/api/v1/developer",
    "view_db_config": "/api/v1/developer/schema",
    "view_db_schema": "/api/v1/developer/schema-intelligence", 
    "view_api_key": "/api/v1/developer/api_key",
    "view_validation": "/api/v1/validation",
    "view_webhooks": "/api/v1/webhooks",
    
    # Profile routes
    "view_profile": "/api/v1/profile/view",
    "manage_theme": "/api/v1/profile/theme",
    
    # Home/Monitoring routes
    "view_home": "/api/v1/home",
    "view_monitoring": "/api/v1/monitoring",
    "view_usage": "/api/v1/usage",

    # Settings routes
    "view_settings": "/api/v1/settings",
    "manage_account": "/api/v1/settings/account",
    "manage_security": "/api/v1/settings/security",
    "manage_notifications": "/api/v1/settings/notifications",
    "manage_preferences": "/api/v1/settings/preferences",
}

# Menu categories and their display names
MENU_CATEGORIES = {
    "administration": "Administration",
    "studio": "Studio",
    "developer": "Developer", 
    "profile": "Profile",
    "home": "Home",
    "settings": "Settings"
}

async def fix_menu_permissions():
    """Comprehensive fix for menu permission URLs and structure"""
    async with AsyncSessionLocal() as session:
        print("🔍 Starting comprehensive menu permission fix...")
        
        # 1. Fix MasterPermissionMenu entries
        print("\n🔧 Fixing MasterPermissionMenu URL patterns:")
        master_perms = await session.execute(select(MasterPermissionMenu))
        master_perms = master_perms.scalars().all()
        
        updated_master = 0
        for perm in master_perms:
            if perm.name in CORRECT_URL_MAPPINGS:
                correct_url = CORRECT_URL_MAPPINGS[perm.name]
                if perm.url_pattern != correct_url:
                    print(f"  Updating {perm.name}: {perm.url_pattern} → {correct_url}")
                    stmt = update(MasterPermissionMenu).where(
                        MasterPermissionMenu.id == perm.id
                    ).values(url_pattern=correct_url)
                    await session.execute(stmt)
                    updated_master += 1
                else:
                    print(f"  ✅ {perm.name}: {perm.url_pattern} (correct)")
        
        # 2. Fix MenuItem entries
        print("\n🔧 Fixing MenuItem URL patterns:")
        menu_items = await session.execute(select(MenuItem))
        menu_items = menu_items.scalars().all()
        
        updated_items = 0
        for item in menu_items:
            if item.name in CORRECT_URL_MAPPINGS:
                correct_url = CORRECT_URL_MAPPINGS[item.name]
                if item.url_pattern != correct_url:
                    print(f"  Updating {item.name}: {item.url_pattern} → {correct_url}")
                    stmt = update(MenuItem).where(
                        MenuItem.id == item.id
                    ).values(url_pattern=correct_url)
                    await session.execute(stmt)
                    updated_items += 1
                else:
                    print(f"  ✅ {item.name}: {item.url_pattern} (correct)")
        
        # 3. Add missing menu items
        print("\n➕ Adding missing menu items:")
        existing_names = {item.name for item in menu_items}
        
        # Get all menu categories
        from backend.models import MenuCategory
        categories = await session.execute(select(MenuCategory))
        category_map = {cat.name: cat for cat in categories.scalars().all()}
        
        # Add missing items
        for name, url_pattern in CORRECT_URL_MAPPINGS.items():
            if name not in existing_names:
                # Determine category from URL pattern
                category_name = None
                for cat_name in MENU_CATEGORIES:
                    if cat_name in url_pattern:
                        category_name = cat_name
                        break
                
                # Special handling for onboarding
                if "/onboarding/" in url_pattern:
                    category_name = "administration"
                elif any(prefix in url_pattern for prefix in ["/agents", "/templates", "/executions", "/sessions"]):
                    category_name = "studio"
                
                if category_name and category_name in category_map:
                    category = category_map[category_name]
                    display_name = name.replace("view_", "").replace("manage_", "").replace("_", " ").title()
                    
                    new_item = MenuItem(
                        category_id=category.id,
                        name=name,
                        display_name=display_name,
                        url_pattern=url_pattern,
                        route=url_pattern.replace("/api/v1", ""),
                        icon="Circle",  # Default icon
                        sort_order=100,  # Will be updated later
                        is_menu_item=True,
                        is_active=True
                    )
                    session.add(new_item)
                    print(f"  Added missing menu item: {name} → {url_pattern}")
                    updated_items += 1
        
        # 4. Commit all changes
        if updated_master > 0 or updated_items > 0:
            await session.commit()
            print(f"\n✅ Updated {updated_master} master permissions and {updated_items} menu items")
        else:
            print("\n✅ No menu permission updates needed")
        
        # 5. Verify the fixes
        print("\n📋 Verification - Current menu structure:")
        print("=" * 50)
        
        # Show categories and their items
        for cat_name, cat_display in MENU_CATEGORIES.items():
            print(f"\n{cat_display} Category:")
            print("-" * 30)
            
            # Get items in this category
            stmt = select(MenuItem).join(MenuItem.category).where(
                MenuCategory.name == cat_name
            ).order_by(MenuItem.sort_order)
            result = await session.execute(stmt)
            items = result.scalars().all()
            
            for item in items:
                status = "✅" if item.name in CORRECT_URL_MAPPINGS and item.url_pattern == CORRECT_URL_MAPPINGS[item.name] else "❌"
                print(f"  {status} {item.name}: {item.url_pattern}")
        
        # Special handling for onboarding
        print(f"\nAdministration/Onboarding Special Cases:")
        print("-" * 30)
        stmt = select(MenuItem).where(MenuItem.name == "signup")
        result = await session.execute(stmt)
        signup_item = result.scalar_one_or_none()
        if signup_item:
            expected = CORRECT_URL_MAPPINGS["signup"]
            status = "✅" if signup_item.url_pattern == expected else "❌"
            print(f"  {status} signup: {signup_item.url_pattern}")

async def main():
    """Main execution function"""
    print("=== COMPREHENSIVE MENU PERMISSION FIXER ===")
    print("This script corrects all menu permissions and URL patterns\n")
    
    try:
        await fix_menu_permissions()
        print("\n🎉 Comprehensive menu permission fix completed!")
        print("\nNext steps:")
        print("1. Restart the backend server")
        print("2. Test menu access with different user roles")
        print("3. Verify that all API endpoints work correctly")
        print("4. Test frontend navigation and permission checks")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        raise

if __name__ == "__main__":
    asyncio.run(main())