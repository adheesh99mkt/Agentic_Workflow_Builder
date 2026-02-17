"""
Quick fix: Make workspace_roles.workspace_id nullable for platform-level roles.

Platform admins need a workspace_role with workspace_id = NULL (platform-level).
"""

import asyncio
import asyncpg
from urllib.parse import urlparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from config import settings

async def fix_workspace_roles():
    """Make workspace_roles.workspace_id nullable"""

    db_url = settings.database_url.replace("postgresql+asyncpg://", "postgresql://")
    parsed = urlparse(db_url)

    conn = await asyncpg.connect(
        host=parsed.hostname,
        port=parsed.port or 5432,
        user=parsed.username,
        password=parsed.password,
        database=parsed.path.lstrip('/')
    )

    try:
        print("=" * 80)
        print("FIXING WORKSPACE_ROLES.WORKSPACE_ID CONSTRAINT")
        print("=" * 80)

        print("\nMaking workspace_roles.workspace_id nullable...")
        await conn.execute("""
            ALTER TABLE workspace_roles
            ALTER COLUMN workspace_id DROP NOT NULL;
        """)
        print("[OK] workspace_roles.workspace_id is now NULLABLE")

        print("\n" + "=" * 80)
        print("[SUCCESS] Migration complete!")
        print("=" * 80)
        print("\nPlatform-level workspace_roles can now have workspace_id = NULL")
        print("=" * 80)

    except Exception as e:
        print(f"\n[ERROR] Migration failed: {e}")
        if "does not exist" in str(e):
            print("[NOTE] Constraint might not exist - this is OK")
    finally:
        await conn.close()

if __name__ == "__main__":
    asyncio.run(fix_workspace_roles())
