"""
Check consumer_admin menu mappings
"""
import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy import select
from models import WorkspaceRole, MasterRole, RoleMenuItemMapping, MenuItem
from config import settings

async def check_consumer_admin_menu():
    engine = create_async_engine(settings.database_url.replace('postgresql://', 'postgresql+asyncpg://'))
    
    async with AsyncSession(engine) as session:
        # Get the consumer_admin master role
        consumer_admin_role_result = await session.execute(
            select(MasterRole)
            .where(MasterRole.name == 'consumer_admin')
        )
        consumer_admin_role = consumer_admin_role_result.scalars().first()
        
        if consumer_admin_role:
            print(f'Found consumer_admin role: {consumer_admin_role.id}')
            
            # Get all workspace roles for consumer_admin
            workspace_roles_result = await session.execute(
                select(WorkspaceRole)
                .where(WorkspaceRole.master_role_id == consumer_admin_role.id)
            )
            workspace_roles = workspace_roles_result.scalars().all()
            
            for workspace_role in workspace_roles:
                print(f'\nWorkspace role: {workspace_role.id}')
                
                # Get menu items for this workspace role
                menu_items_result = await session.execute(
                    select(MenuItem)
                    .join(RoleMenuItemMapping)
                    .where(
                        RoleMenuItemMapping.workspace_role_id == workspace_role.id,
                        RoleMenuItemMapping.is_visible == True
                    )
                )
                menu_items = menu_items_result.scalars().all()
                
                print(f'Menu items for consumer_admin workspace role {workspace_role.id}:')
                for item in menu_items:
                    print(f'  - {item.name}: {item.display_name} ({item.route})')
        else:
            print('Consumer admin role not found!')
        
        # Close the engine
        await engine.dispose()

if __name__ == "__main__":
    asyncio.run(check_consumer_admin_menu())