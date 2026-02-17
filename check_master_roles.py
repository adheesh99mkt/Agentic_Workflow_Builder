import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy import select
from models import MasterRole, WorkspaceRole
from config import settings

async def check_master_roles():
    engine = create_async_engine(settings.database_url.replace('postgresql://', 'postgresql+asyncpg://'))
    
    async with AsyncSession(engine) as session:
        # Get all master roles
        master_roles_result = await session.execute(select(MasterRole))
        master_roles = master_roles_result.scalars().all()
        
        print('Master Roles:')
        for role in master_roles:
            role_id = str(role.id)
            print(f'  {role.name} ({role.display_name}) - ID: {role_id}')
        
        # Get all workspace roles and their master roles
        print('\nWorkspace Roles:')
        ws_roles_result = await session.execute(select(WorkspaceRole))
        ws_roles = ws_roles_result.scalars().all()
        
        for ws_role in ws_roles:
            ws_role_id = str(ws_role.id)
            if ws_role.master_role_id:
                master_role_result = await session.execute(
                    select(MasterRole).where(MasterRole.id == ws_role.master_role_id)
                )
                master_role = master_role_result.scalars().first()
                if master_role:
                    print(f'  Workspace Role ID: {ws_role_id[:8]}... -> Master Role: {master_role.name}')
                else:
                    master_role_id = str(ws_role.master_role_id)
                    print(f'  Workspace Role ID: {ws_role_id[:8]}... -> Master Role: None (ID: {master_role_id})')
            else:
                print(f'  Workspace Role ID: {ws_role_id[:8]}... -> No master role')
        
        await engine.dispose()

if __name__ == '__main__':
    asyncio.run(check_master_roles())