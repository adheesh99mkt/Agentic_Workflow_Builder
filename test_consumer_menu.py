import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy import select
from models import User, MenuItem, RoleMenuItemMapping, WorkspaceRole, MasterRole
from services.menu_service import MenuService
from config import settings

async def test_consumer_admin_menu():
    engine = create_async_engine(settings.database_url.replace('postgresql://', 'postgresql+asyncpg://'))
    
    async with AsyncSession(engine) as session:
        try:
            # Get test consumer_admin user
            user_result = await session.execute(
                select(User).where(User.email == 'test_consumer_admin@platform.com')
            )
            user = user_result.scalars().first()
            
            if not user:
                print("Test consumer_admin user not found!")
                return
            
            print(f"Testing menu for user: {user.email}")
            print(f"User ID: {user.id}")
            print(f"Keycloak ID: {user.keycloak_id}")
            print(f"Workspace Role ID: {user.workspace_role_id}")
            
            # Test the menu service directly
            menu_items = await MenuService.get_user_menu_items(session, str(user.keycloak_id))
            
            print(f"\nMenu Items ({len(menu_items)}):")
            for item in menu_items:
                print(f"  {item['display_name']} ({item['name']}) - Category: {item['category_name']}")
            
            # Check specifically for developer items
            dev_items = [item for item in menu_items if item['category_name'] == 'developer']
            print(f"\nDeveloper Menu Items ({len(dev_items)}):")
            for item in dev_items:
                print(f"  ✅ {item['display_name']} ({item['name']}) -> {item['route']}")
            
            if not dev_items:
                print("❌ No developer menu items found!")
            
            await engine.dispose()
            
        except Exception as e:
            print(f"Error: {e}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_consumer_admin_menu())