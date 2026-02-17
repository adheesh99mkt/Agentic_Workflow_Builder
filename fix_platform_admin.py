"""
Script to fix the platform admin user's role mapping
"""
import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy import select, update
from models import User, WorkspaceRole, MasterRole
from config import settings
import uuid

async def fix_platform_admin_role():
    engine = create_async_engine(settings.database_url.replace('postgresql://', 'postgresql+asyncpg://'))
    
    async with AsyncSession(engine) as session:
        # Get the platform admin user
        platform_admin_user_result = await session.execute(
            select(User)
            .where(User.email == 'sgsadmin@sgstechsolutions.com')
        )
        platform_admin_user = platform_admin_user_result.scalars().first()
        
        if platform_admin_user:
            print(f'Found platform admin user: {platform_admin_user.email}')
            print(f'Current workspace_role_id: {platform_admin_user.workspace_role_id}')
            
            # Get the current workspace role
            current_workspace_role_result = await session.execute(
                select(WorkspaceRole)
                .where(WorkspaceRole.id == platform_admin_user.workspace_role_id)
            )
            current_workspace_role = current_workspace_role_result.scalars().first()
            
            if current_workspace_role:
                print(f'Current workspace role master_role_id: {current_workspace_role.master_role_id}')
                
                # Get the correct platform_admin master role
                platform_admin_master_role_result = await session.execute(
                    select(MasterRole)
                    .where(MasterRole.name == 'platform_admin')
                )
                platform_admin_master_role = platform_admin_master_role_result.scalars().first()
                
                if platform_admin_master_role:
                    print(f'Found platform_admin master role: {platform_admin_master_role.id}')
                    
                    # Update the user's workspace role to point to the correct master role
                    # First, find or create a workspace role for platform_admin in the user's workspace
                    correct_workspace_role_result = await session.execute(
                        select(WorkspaceRole)
                        .where(
                            WorkspaceRole.workspace_id == platform_admin_user.workspace_id,
                            WorkspaceRole.master_role_id == platform_admin_master_role.id
                        )
                    )
                    correct_workspace_role = correct_workspace_role_result.scalars().first()
                    
                    if correct_workspace_role:
                        print(f'Found correct workspace role: {correct_workspace_role.id}')
                        # Update the user to use the correct workspace role
                        platform_admin_user.workspace_role_id = correct_workspace_role.id
                        platform_admin_user.auth_role_id = platform_admin_master_role.id
                        platform_admin_user.auth_role = 'platform_admin'
                        
                        await session.commit()
                        print('Successfully updated platform admin user role!')
                    else:
                        print('Correct workspace role not found, creating...')
                        # Create a new workspace role for platform_admin
                        new_workspace_role = WorkspaceRole(
                            workspace_id=platform_admin_user.workspace_id,
                            master_role_id=platform_admin_master_role.id,
                            is_system_role=True,
                            custom_role_name='Platform Admin',
                            custom_role_description='System administrator with full access'
                        )
                        session.add(new_workspace_role)
                        await session.flush()  # Get the new ID
                        
                        # Update the user
                        platform_admin_user.workspace_role_id = new_workspace_role.id
                        platform_admin_user.auth_role_id = platform_admin_master_role.id
                        platform_admin_user.auth_role = 'platform_admin'
                        
                        await session.commit()
                        print(f'Successfully created and updated platform admin user role! New workspace role: {new_workspace_role.id}')
                else:
                    print('Platform admin master role not found!')
            else:
                print('Current workspace role not found!')
        else:
            print('Platform admin user not found!')
        
        # Close the engine
        await engine.dispose()

if __name__ == "__main__":
    asyncio.run(fix_platform_admin_role())