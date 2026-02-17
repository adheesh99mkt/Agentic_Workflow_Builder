import asyncio
import uuid
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy import select
from models import User, Workspace, WorkspaceRole, MasterRole
from config import settings

async def create_test_user():
    engine = create_async_engine(settings.database_url.replace('postgresql://', 'postgresql+asyncpg://'))
    
    async with AsyncSession(engine) as session:
        try:
            # Get the platform workspace
            workspace_result = await session.execute(
                select(Workspace).where(Workspace.name == 'Platform')
            )
            workspace = workspace_result.scalars().first()
            
            if not workspace:
                print('Platform workspace not found!')
                return
            
            # Get platform_admin master role
            master_role_result = await session.execute(
                select(MasterRole).where(MasterRole.name == 'platform_admin')
            )
            master_role = master_role_result.scalars().first()
            
            if not master_role:
                print('Platform admin master role not found!')
                return
            
            # Get platform_admin workspace role
            ws_role_result = await session.execute(
                select(WorkspaceRole)
                .where(WorkspaceRole.workspace_id == workspace.id)
                .where(WorkspaceRole.master_role_id == master_role.id)
            )
            workspace_role = ws_role_result.scalars().first()
            
            if not workspace_role:
                print('Platform admin workspace role not found!')
                return
            
            # Create test user
            user = User(
                id=uuid.uuid4(),
                keycloak_id=uuid.uuid4(),
                email='test@platform.com',
                name='Test Platform Admin',
                workspace_id=workspace.id,
                workspace_role_id=workspace_role.id,
                is_active=True
            )
            
            session.add(user)
            await session.commit()
            
            print(f'✅ Created test user: {user.email}')
            print(f'   User ID: {user.id}')
            print(f'   Workspace Role: {workspace_role.id}')
            print(f'   Master Role: {master_role.display_name}')
            
            # Store user info for later use
            user_id = user.id
            user_email = user.email
            
            await engine.dispose()
            
        except Exception as e:
            await session.rollback()
            print(f'❌ Failed to create test user: {e}')
            raise

if __name__ == '__main__':
    asyncio.run(create_test_user())