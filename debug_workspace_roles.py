import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy import select
from models import User, WorkspaceRole, MasterRole, RoleMenuItemMapping
from config import settings

async def debug_workspace_roles():
    engine = create_async_engine(settings.database_url.replace('postgresql://', 'postgresql+asyncpg://'))
    
    async with AsyncSession(engine) as session:
        # Get the platform admin user
        user_result = await session.execute(
            select(User).where(User.email == 'sgsadmin@sgstechsolutions.com')
        )
        user = user_result.scalars().first()
        
        print(f'User: {user.email}')
        print(f'User workspace_role_id: {user.workspace_role_id}')
        
        # Get the workspace role
        if user.workspace_role_id:
            ws_role_result = await session.execute(
                select(WorkspaceRole).where(WorkspaceRole.id == user.workspace_role_id)
            )
            workspace_role = ws_role_result.scalars().first()
            
            print(f'Workspace Role: {workspace_role}')
            if workspace_role:
                print(f'  Master Role ID: {workspace_role.master_role_id}')
                
                # Get master role
                master_role_result = await session.execute(
                    select(MasterRole).where(MasterRole.id == workspace_role.master_role_id)
                )
                master_role = master_role_result.scalars().first()
                master_role_name = master_role.name if master_role else 'None'
                print(f'  Master Role: {master_role_name}')
                
                # Check role-menu mappings
                mappings_result = await session.execute(
                    select(RoleMenuItemMapping).where(
                        RoleMenuItemMapping.workspace_role_id == workspace_role.id
                    )
                )
                mappings = mappings_result.scalars().all()
                print(f'  Role-Menu Mappings: {len(mappings)}')
                
                # Check if there are any mappings at all
                all_mappings_result = await session.execute(select(RoleMenuItemMapping))
                all_mappings = all_mappings_result.scalars().all()
                print(f'  Total mappings in DB: {len(all_mappings)}')
        
        await engine.dispose()

if __name__ == '__main__':
    asyncio.run(debug_workspace_roles())