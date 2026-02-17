import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy import select
from models import User, WorkspaceRole, MasterRole
from config import settings

async def check_test_users():
    engine = create_async_engine(settings.database_url.replace('postgresql://', 'postgresql+asyncpg://'))
    
    async with AsyncSession(engine) as session:
        # Get all test users
        result = await session.execute(select(User).where(User.email.like('test_%')))
        users = result.scalars().all()
        
        print("Test Users:")
        for user in users:
            print(f"  {user.email}")
            print(f"    ID: {user.id}")
            print(f"    Workspace Role ID: {user.workspace_role_id}")
            
            # Get the workspace role
            if user.workspace_role_id:
                ws_role_result = await session.execute(
                    select(WorkspaceRole).where(WorkspaceRole.id == user.workspace_role_id)
                )
                ws_role = ws_role_result.scalars().first()
                if ws_role:
                    print(f"    Master Role: {ws_role.master_role_id}")
                    
                    # Get master role name
                    master_role_result = await session.execute(
                        select(MasterRole).where(MasterRole.id == ws_role.master_role_id)
                    )
                    master_role = master_role_result.scalars().first()
                    if master_role:
                        print(f"    Role Name: {master_role.name} ({master_role.display_name})")
        
        await engine.dispose()

if __name__ == "__main__":
    asyncio.run(check_test_users())