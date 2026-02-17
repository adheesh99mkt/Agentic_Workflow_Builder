import asyncio
from sqlalchemy import text
from database import AsyncSessionLocal
import traceback

async def fix_enum():
    WORKSPACE_ID = "00000000-0000-0000-0000-000000000001"
    
    try:
        async with AsyncSessionLocal() as session:
            print("Updating workspace to uppercase Enums...")
            # Try setting status to 'ACTIVE' (uppercase) in case SQLAlchemy expects that
            await session.execute(text(f"UPDATE public.workspaces SET status = 'ACTIVE' WHERE id = '{WORKSPACE_ID}'"))
            # Also ensure db_type is 'postgresql' (lowercase usually works, but maybe 'POSTGRESQL'?)
            # Let's keep 'postgresql' for now as the Enum value is definitely lowercase "postgresql"
            await session.commit()
            print("Done.")

    except Exception as e:
        traceback.print_exc()
        print(f"ERROR: {e}")

if __name__ == "__main__":
    asyncio.run(fix_enum())
