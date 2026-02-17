import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy import select
from models import User, MenuItem, RoleMenuItemMapping, WorkspaceRole, MasterRole
from services.menu_service import MenuService
from config import settings

async def comprehensive_menu_test():
    engine = create_async_engine(settings.database_url.replace('postgresql://', 'postgresql+asyncpg://'))
    
    async with AsyncSession(engine) as session:
        try:
            print("=== COMPREHENSIVE MENU ACCESS TEST ===\n")
            
            # Test all test users
            test_emails = [
                'test_platform_admin@platform.com',
                'test_consumer_admin@platform.com', 
                'test_workspace_admin@platform.com',
                'test_workspace_user@platform.com'
            ]
            
            for email in test_emails:
                print(f"--- Testing {email} ---")
                
                # Get user
                user_result = await session.execute(
                    select(User).where(User.email == email)
                )
                user = user_result.scalars().first()
                
                if not user:
                    print(f"  ❌ User not found!")
                    continue
                
                # Get role info
                ws_role_result = await session.execute(
                    select(WorkspaceRole).where(WorkspaceRole.id == user.workspace_role_id)
                )
                ws_role = ws_role_result.scalars().first()
                
                if ws_role:
                    master_role_result = await session.execute(
                        select(MasterRole).where(MasterRole.id == ws_role.master_role_id)
                    )
                    master_role = master_role_result.scalars().first()
                    if master_role:
                        print(f"  Role: {master_role.display_name} ({master_role.name})")
                
                # Test menu service
                menu_items = await MenuService.get_user_menu_items(session, str(user.keycloak_id))
                
                print(f"  Total menu items: {len(menu_items)}")
                
                # Categorize items
                categories = {}
                for item in menu_items:
                    cat = item['category_name']
                    if cat not in categories:
                        categories[cat] = []
                    categories[cat].append(item)
                
                # Display by category
                for cat_name, items in categories.items():
                    print(f"  📁 {cat_name.upper()}: {len(items)} items")
                    for item in items:
                        print(f"    • {item['display_name']} ({item['name']})")
                
                # Check developer access specifically
                dev_items = [item for item in menu_items if item['category_name'] == 'developer']
                dev_status = "✅ YES" if len(dev_items) > 0 else "❌ NO"
                print(f"  Developer menu access: {dev_status} ({len(dev_items)} items)")
                
                if dev_items:
                    for item in dev_items:
                        print(f"    - {item['display_name']} -> {item['route']}")
                
                print()
            
            await engine.dispose()
            
        except Exception as e:
            print(f"Error: {e}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(comprehensive_menu_test())