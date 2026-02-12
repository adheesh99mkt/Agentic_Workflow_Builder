import asyncio
from sqlalchemy import select, text
from database import AsyncSessionLocal, init_db
from models import Tenant, User, TenantStatus, DBType, UserRole
import uuid
import traceback

async def fix_tenant():
    TENANT_ID = uuid.UUID("00000000-0000-0000-0000-000000000001")
    USER_ID = uuid.UUID("00000000-0000-0000-0000-000000000001")
    
    print(f"DEBUG: TenantStatus.active = {TenantStatus.active.value}")
    print(f"DEBUG: DBType.postgresql = {DBType.postgresql.value}")
    
    try:
        # print("Initializing DB...")
        # await init_db()
        
        async with AsyncSessionLocal() as session:
            # Delete existing to be clean (raw sql)
            print("Deleting existing (if any)...")
            try:
                await session.execute(text(f"DELETE FROM public.users WHERE id = '{USER_ID}'"))
                await session.execute(text(f"DELETE FROM public.tenants WHERE id = '{TENANT_ID}'"))
                await session.commit()
            except Exception as e:
                print(f"Delete failed (ignoring): {e}")
                await session.rollback()
            
            print("Creating default tenant ORM...")
            # Use ORM to ensure Enums are handled correctly
            t = Tenant(
                id=TENANT_ID,
                name="Default Tenant",
                slug="default",
                status=TenantStatus.active,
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
                tenant_id=TENANT_ID,
                role=UserRole.tenant_admin,
                is_active=True
            )
            session.add(u)
            
            await session.commit()
            print("Done successfully.")

    except Exception as e:
        traceback.print_exc()
        print(f"ERROR: {e}")

if __name__ == "__main__":
    asyncio.run(fix_tenant())
