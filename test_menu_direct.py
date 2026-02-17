import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy import select
from models import User, MenuItem, RoleMenuItemMapping, WorkspaceRole, MasterRole
from services.menu_service import MenuService
from config import settings

async def test_menu_direct():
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
                
                # Let's check what's in the database for this user's role
                print("\nChecking database mappings...")
                ws_role_result = await session.execute(
                    select(WorkspaceRole).where(WorkspaceRole.id == user.workspace_role_id)
                )
                ws_role = ws_role_result.scalars().first()
                
                if ws_role:
                    print(f"Workspace Role: {ws_role.id}")
                    print(f"Master Role ID: {ws_role.master_role_id}")
                    
                    master_role_result = await session.execute(
                        select(MasterRole).where(MasterRole.id == ws_role.master_role_id)
                    )
                    master_role = master_role_result.scalars().first()
                    if master_role:
                        print(f"Master Role: {master_role.name} ({master_role.display_name})")
                    
                    # Check mappings
                    mappings_result = await session.execute(
                        select(RoleMenuItemMapping)
                        .where(RoleMenuItemMapping.workspace_role_id == ws_role.id)
                        .where(RoleMenuItemMapping.is_visible == True)
                    )
                    mappings = mappings_result.scalars().all()
                    
                    print(f"\nRole mappings ({len(mappings)}):")
                    for mapping in mappings:
                        item_result = await session.execute(
                            select(MenuItem).where(MenuItem.id == mapping.menu_item_id)
                        )
                        item = item_result.scalars().first()
                        if item:
                            print(f"  {item.name} - {item.display_name} (Category: {item.category_id})")
            
            await engine.dispose()
            
        except Exception as e:
            print(f"Error: {e}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_menu_direct())