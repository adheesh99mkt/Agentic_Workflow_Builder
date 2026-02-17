"""
Migration: Fix Custom Role Constraint
Author: System
Date: 2026-02-10

Updates workspace_roles constraint so custom roles ALWAYS have a base master_role_id.

Custom roles = Base role (master_role_id) + Custom name + Extra permissions
"""

import asyncio
import asyncpg
from urllib.parse import urlparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from config import settings


async def migrate():
    """Execute migration"""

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
        print("MIGRATION: Fix Custom Role Constraint")
        print("=" * 80)

        # Drop old constraint
        print("\n[STEP 1/2] Dropping old constraint...")
        await conn.execute("""
            ALTER TABLE workspace_roles
            DROP CONSTRAINT IF EXISTS chk_role_type;
        """)
        print("  [OK] Dropped old constraint")

        # Add new constraint
        print("\n[STEP 2/2] Adding new constraint...")
        await conn.execute("""
            ALTER TABLE workspace_roles
            ADD CONSTRAINT chk_custom_role_has_base
            CHECK (
                -- System roles: custom_role_name must be NULL
                (is_system_role = TRUE AND custom_role_name IS NULL) OR
                -- Custom roles: must have both master_role_id and custom_role_name
                (is_system_role = FALSE AND custom_role_name IS NOT NULL AND master_role_id IS NOT NULL)
            );
        """)
        print("  [OK] Added new constraint")

        print("\n" + "=" * 80)
        print("[SUCCESS] Custom Role Constraint Fixed!")
        print("=" * 80)
        print("\nConstraint Rules:")
        print("  - System roles: master_role_id + custom_role_name = NULL")
        print("  - Custom roles: master_role_id (base) + custom_role_name (name)")
        print("\nCustom Role Creation Rules:")
        print("  - Workspace Admin: Can choose base = workspace_admin OR workspace_user")
        print("  - Consumer Admin: Can choose base = consumer_admin, workspace_admin, OR workspace_user")
        print("  - Platform Admin: Can choose base = any of 4 roles")
        print("=" * 80)

    except Exception as e:
        print(f"\n[ERROR] Migration failed: {e}")
        import traceback
        traceback.print_exc()
        raise
    finally:
        await conn.close()


if __name__ == "__main__":
    asyncio.run(migrate())
