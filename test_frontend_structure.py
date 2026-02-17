import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy import select
from models import User
from middleware.auth import get_user_menu_items, build_nested_menu_tree
from config import settings

async def test_frontend_menu_structure():
    engine = create_async_engine(settings.database_url.replace('postgresql://', 'postgresql+asyncpg://'))
    
    async with AsyncSession(engine) as session:
        try:
            # Get test platform_admin user
            user_result = await session.execute(
                select(User).where(User.email == 'test_platform_admin@platform.com')
            )
            user = user_result.scalars().first()
            
            if not user:
                print("Test user not found!")
                return
            
            print(f"Testing menu structure for: {user.email}")
            
            # Get flat menu items (this is what get_user_menu_items returns)
            flat_items = await get_user_menu_items(session, str(user.keycloak_id))
            
            print(f"\nFlat items count: {len(flat_items)}")
            print("Sample flat items:")
            for item in flat_items[:5]:
                print(f"  {item['display_name']} - Category: {item['category']}")
            
            # Build nested structure (this is what the frontend receives)
            nested_menu = build_nested_menu_tree(flat_items)
            
            print(f"\nNested menu count: {len(nested_menu)}")
            print("Categories:")
            for category in nested_menu:
                print(f"  ID: {category['id']}")
                print(f"  Name: {category['name']}")
                print(f"  Display Name: {category['display_name']}")
                print(f"  Children: {len(category['children'])}")
                if category['name'] == 'developer':
                    print("  DEVELOPER CATEGORY FOUND!")
                    for child in category['children']:
                        print(f"    - {child['display_name']} ({child['name']})")
                print()
            
            await engine.dispose()
            
        except Exception as e:
            print(f"Error: {e}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_frontend_menu_structure())