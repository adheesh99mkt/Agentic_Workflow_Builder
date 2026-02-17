"""
Temporary script to check role mappings in the database
"""
import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy import select
from models import User, WorkspaceRole, MasterRole
from config import settings

async def check_role_mapping():
    engine = create_async_engine(settings.database_url.replace('postgresql://', 'postgresql+asyncpg://'))
    
    async with AsyncSession(engine) as session:
        # Check the platform_admin user's workspace role
        platform_admin_user_result = await session.execute(
            select(User)
            .where(User.email == 'sgsadmin@sgstechsolutions.com')
        )
        platform_admin_user = platform_admin_user_result.scalars().first()
        
        if platform_admin_user:
            print('Platform admin user found:', platform_admin_user.email)
            print('Workspace role ID:', platform_admin_user.workspace_role_id)
            
            # Get the workspace role details
            workspace_role_result = await session.execute(
                select(WorkspaceRole)
                .where(WorkspaceRole.id == platform_admin_user.workspace_role_id)
            )
            workspace_role = workspace_role_result.scalars().first()
            
            if workspace_role:
                print('Workspace role master_role_id:', workspace_role.master_role_id)
                
                # Get the master role details
                master_role_result = await session.execute(
                    select(MasterRole)
                    .where(MasterRole.id == workspace_role.master_role_id)
                )
                master_role = master_role_result.scalars().first()
                
                if master_role:
                    print('Master role name:', master_role.name)
                    print('Master role display name:', master_role.display_name)
                else:
                    print('Master role not found!')
            else:
                print('Workspace role not found!')
        else:
            print('Platform admin user not found!')
        
        # Check all master roles
        print('\nAll master roles in the system:')
        master_roles_result = await session.execute(select(MasterRole))
        master_roles = master_roles_result.scalars().all()
        for role in master_roles:
            print('  - ID:', role.id, ', Name:', role.name, ', Display:', role.display_name)
        
        # Close the engine
        await engine.dispose()

if __name__ == "__main__":
    asyncio.run(check_role_mapping())