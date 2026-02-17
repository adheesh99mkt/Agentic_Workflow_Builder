import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy import select
from models import User, WorkspaceRole, MasterRole, RoleMenuItemMapping, MenuItem
from config import settings

async def test_menu_access():
    engine = create_async_engine(settings.database_url.replace('postgresql://', 'postgresql+asyncpg://'))
    
    async with AsyncSession(engine) as session:
        # Get a platform admin user
        user_result = await session.execute(
            select(User).where(User.email == 'test@platform.com')
        )
        user = user_result.scalars().first()
        
        if not user:
            print('No platform admin user found!')
            return
            
        print(f'Testing menu access for user: {user.email}')
        
        # Get user's workspace role
        ws_role_result = await session.execute(
            select(WorkspaceRole).where(WorkspaceRole.id == user.workspace_role_id)
        )
        workspace_role = ws_role_result.scalars().first()
        
        if not workspace_role:
            print('No workspace role found for user!')
            return
            
        # Get master role
        master_role_result = await session.execute(
            select(MasterRole).where(MasterRole.id == workspace_role.master_role_id)
        )
        master_role = master_role_result.scalars().first()
        
        print(f'User role: {master_role.display_name}')
        
        # Get accessible menu items
        menu_items_result = await session.execute(
            select(MenuItem)
            .join(RoleMenuItemMapping)
            .where(RoleMenuItemMapping.workspace_role_id == workspace_role.id)
            .where(RoleMenuItemMapping.is_visible == True)
            .order_by(MenuItem.name)
        )
        menu_items = menu_items_result.scalars().all()
        
        print(f'\nAccessible menu items ({len(menu_items)}):')
        for item in menu_items:
            print(f'  - {item.display_name} ({item.name})')
        
        # Check specific items
        item_names = [item.name for item in menu_items]
        print('\nSpecific access checks:')
        roles_access = 'YES' if 'view_roles' in item_names else 'NO'
        consumers_access = 'YES' if 'view_consumers' in item_names else 'NO'
        workspaces_access = 'YES' if 'view_workspaces' in item_names else 'NO'
        
        print(f'  Roles tab: {roles_access}')
        print(f'  Consumers tab: {consumers_access}')
        print(f'  Workspaces tab: {workspaces_access}')
        
        await engine.dispose()

if __name__ == '__main__':
    asyncio.run(test_menu_access())