import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy import select
from models import MenuItem, RoleMenuItemMapping, WorkspaceRole, MasterRole
from config import settings

async def check_menu_items():
    engine = create_async_engine(settings.database_url.replace('postgresql://', 'postgresql+asyncpg://'))
    
    async with AsyncSession(engine) as session:
        # Get all menu items
        result = await session.execute(select(MenuItem))
        items = result.scalars().all()
        
        print("Menu Items:")
        for item in items:
            print(f"  {item.name} - {item.display_name}")
        
        print("\nDeveloper Menu Items:")
        dev_items = [item for item in items if item.name in ['view_db_config', 'view_db_schema', 'view_api_key']]
        for item in dev_items:
            print(f"  {item.name} - {item.display_name}")
        
        # Check platform_admin access
        print("\nPlatform Admin Access:")
        platform_admin_result = await session.execute(
            select(MasterRole).where(MasterRole.name == 'platform_admin')
        )
        platform_admin = platform_admin_result.scalars().first()
        
        if platform_admin:
            ws_role_result = await session.execute(
                select(WorkspaceRole).where(WorkspaceRole.master_role_id == platform_admin.id)
            )
            ws_role = ws_role_result.scalars().first()
            
            if ws_role:
                mappings_result = await session.execute(
                    select(RoleMenuItemMapping)
                    .where(RoleMenuItemMapping.workspace_role_id == ws_role.id)
                    .where(RoleMenuItemMapping.is_visible == True)
                )
                mappings = mappings_result.scalars().all()
                
                dev_access = [m for m in mappings if m.menu_item_id in [item.id for item in dev_items]]
                print(f"  Has access to {len(dev_access)} developer items")
                for mapping in dev_access:
                    item_result = await session.execute(
                        select(MenuItem).where(MenuItem.id == mapping.menu_item_id)
                    )
                    item = item_result.scalars().first()
                    if item:
                        print(f"    - {item.name}")
        
        await engine.dispose()

if __name__ == "__main__":
    asyncio.run(check_menu_items())