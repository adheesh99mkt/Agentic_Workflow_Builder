"""
Fix menu URL patterns to match actual API endpoint structure.
This script synchronizes menu permission URLs with the real API routes.
"""

import asyncio
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from backend.database import AsyncSessionLocal
from backend.models import MasterPermissionMenu, MenuItem

# Correct URL mappings based on actual API structure
CORRECT_URL_MAPPINGS = {
    # Administration routes
    "view_users": "/api/v1/administration/users",
    "view_workspaces": "/api/v1/administration/workspaces", 
    "view_roles": "/api/v1/administration/roles",
    "view_consumers": "/api/v1/administration/consumers",
    
    # Developer routes
    "view_db_config": "/api/v1/developer/db_config",
    "view_db_schema": "/api/v1/developer/db_schema",
    "view_api_key": "/api/v1/developer/api_key",
    
    # Profile routes
    "view_profile": "/api/v1/profile/view",
    "manage_theme": "/api/v1/profile/theme",
    
    # Studio routes
    "view_agents": "/api/v1/agents",
    "view_templates": "/api/v1/templates",
    "view_executions": "/api/v1/executions",
    "view_sessions": "/api/v1/sessions",
    
    # Analytics routes
    "view_analytics": "/api/v1/analytics",
    "view_reports": "/api/v1/reports",
    
    # Settings routes
    "view_settings": "/api/v1/settings",
    "manage_account": "/api/v1/settings/account",
    "manage_security": "/api/v1/settings/security",
}

async def fix_menu_urls():
    """Fix menu URL patterns to match actual API endpoints"""
    async with AsyncSessionLocal() as session:
        print("🔍 Analyzing current menu URL patterns...")
        
        # Get all menu items and permissions
        master_perms = await session.execute(select(MasterPermissionMenu))
        master_perms = master_perms.scalars().all()
        
        menu_items = await session.execute(select(MenuItem))
        menu_items = menu_items.scalars().all()
        
        print(f"Found {len(master_perms)} master permissions and {len(menu_items)} menu items")
        
        # Fix MasterPermissionMenu entries
        print("\n🔧 Fixing MasterPermissionMenu URL patterns:")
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
        
        # Fix MenuItem entries
        print("\n🔧 Fixing MenuItem URL patterns:")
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
        
        # Commit changes
        if updated_master > 0 or updated_items > 0:
            await session.commit()
            print(f"\n✅ Updated {updated_master} master permissions and {updated_items} menu items")
        else:
            print("\n✅ No URL patterns needed updating")
        
        # Verify the fixes
        print("\n📋 Verification - Current URL patterns:")
        for name, expected_url in CORRECT_URL_MAPPINGS.items():
            # Check MasterPermissionMenu
            result = await session.execute(
                select(MasterPermissionMenu).where(MasterPermissionMenu.name == name)
            )
            perm = result.scalar_one_or_none()
            if perm:
                status = "✅" if perm.url_pattern == expected_url else "❌"
                print(f"  {status} {name}: {perm.url_pattern}")
            
            # Check MenuItem
            result = await session.execute(
                select(MenuItem).where(MenuItem.name == name)
            )
            item = result.scalar_one_or_none()
            if item:
                status = "✅" if item.url_pattern == expected_url else "❌"
                print(f"  {status} {name} (menu): {item.url_pattern}")

async def main():
    """Main execution function"""
    print("=== MENU URL PATTERN FIXER ===")
    print("This script fixes menu URLs to match actual API endpoints\n")
    
    try:
        await fix_menu_urls()
        print("\n🎉 Menu URL patterns synchronization complete!")
        print("\nNext steps:")
        print("1. Restart the backend server")
        print("2. Test menu access with different user roles")
        print("3. Verify that permission checking works correctly")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        raise

if __name__ == "__main__":
    asyncio.run(main())