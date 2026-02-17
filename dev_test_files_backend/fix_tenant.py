import asyncio
from sqlalchemy import select, text
from database import AsyncSessionLocal, init_db
from models import Workspace, User, WorkspaceStatus, DBType, UserRole
import uuid
import traceback

async def fix_workspace():
    WORKSPACE_ID = uuid.UUID("00000000-0000-0000-0000-000000000001")
    USER_ID = uuid.UUID("00000000-0000-0000-0000-000000000001")
    
    print(f"DEBUG: WorkspaceStatus.active = {WorkspaceStatus.active.value}")
    print(f"DEBUG: DBType.postgresql = {DBType.postgresql.value}")
    
    try:
        # print("Initializing DB...")
        # await init_db()
        
        async with AsyncSessionLocal() as session:
            # Delete existing to be clean (raw sql)
            print("Deleting existing (if any)...")
            try:
                await session.execute(text(f"DELETE FROM public.users WHERE id = '{USER_ID}'"))
                await session.execute(text(f"DELETE FROM public.workspaces WHERE id = '{WORKSPACE_ID}'"))
                await session.commit()
            except Exception as e:
                print(f"Delete failed (ignoring): {e}")
                await session.rollback()
            
            print("Creating default workspace ORM...")
            # Use ORM to ensure Enums are handled correctly
            t = Workspace(
                id=WORKSPACE_ID,
                name="Default Workspace",
                slug="default",
                status=WorkspaceStatus.active,
                db_type=DBType.postgresql,
                db_config={},
                schema_metadata={"tables": []},
                schema_version=1
            )
            session.add(t)
            
            print("Creating default user ORM...")
            u = User(
                id=USER_ID,
                email="admin@example.com",
                keycloak_id=USER_ID,
                workspace_id=WORKSPACE_ID,
                role=UserRole.workspace_admin,
                is_active=True
            )
            session.add(u)
            
            await session.commit()
            print("Done successfully.")

    except Exception as e:
        traceback.print_exc()
        print(f"ERROR: {e}")

if __name__ == "__main__":
    asyncio.run(fix_workspace())
