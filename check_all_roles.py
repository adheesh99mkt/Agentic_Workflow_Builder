import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy import select
from models import WorkspaceRole, MasterRole
from config import settings

async def check_all_roles():
    engine = create_async_engine(settings.database_url.replace('postgresql://', 'postgresql+asyncpg://'))
    
    async with AsyncSession(engine) as session:
        result = await session.execute(select(WorkspaceRole))
        roles = result.scalars().all()
        
        print('All Workspace Roles:')
        for role in roles:
            master_result = await session.execute(
                select(MasterRole).where(MasterRole.id == role.master_role_id)
            )
            master = master_result.scalars().first()
            print(f'  {role.id}: {master.name if master else "Unknown"} - System: {role.is_system_role}')
        
        await engine.dispose()

if __name__ == "__main__":
    asyncio.run(check_all_roles())