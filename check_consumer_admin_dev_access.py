import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy import select
from models import MenuItem, RoleMenuItemMapping, WorkspaceRole, MasterRole
from config import settings

async def check_consumer_admin_access():
    engine = create_async_engine(settings.database_url.replace('postgresql://', 'postgresql+asyncpg://'))
    
    async with AsyncSession(engine) as session:
        # Get consumer_admin role
        result = await session.execute(
            select(MasterRole).where(MasterRole.name == 'consumer_admin')
        )
        consumer_admin = result.scalars().first()
        
        if not consumer_admin:
            print("Consumer Admin role not found!")
            return
        
        print(f"Consumer Admin Role: {consumer_admin.display_name}")
        
        # Get workspace role for consumer_admin
        ws_role_result = await session.execute(
            select(WorkspaceRole).where(WorkspaceRole.master_role_id == consumer_admin.id)
        )
        ws_role = ws_role_result.scalars().first()
        
        if not ws_role:
            print("No workspace role found for consumer_admin!")
            return
        
        print(f"Workspace Role ID: {ws_role.id}")
        
        # Get all menu items
        menu_items_result = await session.execute(select(MenuItem))
        all_menu_items = menu_items_result.scalars().all()
        
        # Get developer menu items
        dev_items = [item for item in all_menu_items if item.name in ['view_db_config', 'view_db_schema', 'view_api_key']]
        print(f"\nDeveloper Menu Items:")
        for item in dev_items:
            print(f"  {item.name} - {item.display_name}")
        
        # Check what menu items consumer_admin has access to
        mappings_result = await session.execute(
            select(RoleMenuItemMapping)
            .where(RoleMenuItemMapping.workspace_role_id == ws_role.id)
            .where(RoleMenuItemMapping.is_visible == True)
        )
        mappings = mappings_result.scalars().all()
        
        print(f"\nConsumer Admin has access to {len(mappings)} menu items:")
        accessible_items = []
        for mapping in mappings:
            item_result = await session.execute(
                select(MenuItem).where(MenuItem.id == mapping.menu_item_id)
            )
            item = item_result.scalars().first()
            if item:
                accessible_items.append(item)
                print(f"  {item.name} - {item.display_name}")
        
        # Check developer access specifically
        dev_access = [item for item in accessible_items if item.name in ['view_db_config', 'view_db_schema', 'view_api_key']]
        print(f"\nDeveloper Menu Access: {len(dev_access)}/3 items")
        for item in dev_access:
            print(f"  ✅ {item.name} - {item.display_name}")
        
        missing_dev = [item for item in dev_items if item not in dev_access]
        if missing_dev:
            print(f"\nMissing Developer Access:")
            for item in missing_dev:
                print(f"  ❌ {item.name} - {item.display_name}")
        else:
            print(f"\n✅ Consumer Admin has FULL access to Developer menu!")
        
        await engine.dispose()

if __name__ == "__main__":
    asyncio.run(check_consumer_admin_access())