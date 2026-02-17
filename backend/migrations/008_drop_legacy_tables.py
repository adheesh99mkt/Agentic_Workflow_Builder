"""
Migration: Drop Legacy Tables (roles, permissions, role_permissions)
Author: System
Date: 2026-02-11

Drops the legacy role/permission tables now that the codebase uses:
- workspace_roles (instead of roles)
- master_permission_menu (instead of permissions)
- role_permission_menu_mapping (instead of role_permissions)
"""

import asyncio
import asyncpg
from urllib.parse import urlparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from config import settings

async def migrate():
    """Drop legacy role and permission tables"""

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
        print("=" * 60)
        print("DROPPING LEGACY TABLES")
        print("=" * 60)

        # Check if tables exist
        tables_to_drop = ['role_permissions', 'permissions', 'roles']
        existing_tables = []

        for table in tables_to_drop:
            result = await conn.fetchval("""
                SELECT EXISTS (
                    SELECT FROM information_schema.tables
                    WHERE table_schema = 'public'
                    AND table_name = $1
                )
            """, table)
            if result:
                existing_tables.append(table)

        if not existing_tables:
            print("\n[OK] No legacy tables found - already cleaned up!")
            print("=" * 60)
            return

        print(f"\nFound legacy tables: {', '.join(existing_tables)}")

        # Check if any data exists
        for table in existing_tables:
            count = await conn.fetchval(f"SELECT COUNT(*) FROM {table}")
            print(f"  - {table}: {count} rows")

        # Update workspace_memberships.role_id FK constraint if needed
        print("\nUpdating workspace_memberships foreign key...")
        try:
            # Check if constraint exists
            constraint_exists = await conn.fetchval("""
                SELECT EXISTS (
                    SELECT 1 FROM information_schema.table_constraints
                    WHERE constraint_name = 'workspace_memberships_role_id_fkey'
                    AND table_name = 'workspace_memberships'
                )
            """)

            if constraint_exists:
                await conn.execute("""
                    ALTER TABLE workspace_memberships
                    DROP CONSTRAINT IF EXISTS workspace_memberships_role_id_fkey
                """)
                print("[OK] Dropped workspace_memberships FK to roles table")

                # Rename role_id to workspace_role_id if column exists
                column_exists = await conn.fetchval("""
                    SELECT EXISTS (
                        SELECT 1 FROM information_schema.columns
                        WHERE table_name = 'workspace_memberships'
                        AND column_name = 'role_id'
                    )
                """)

                if column_exists:
                    # Check if workspace_role_id already exists
                    ws_col_exists = await conn.fetchval("""
                        SELECT EXISTS (
                            SELECT 1 FROM information_schema.columns
                            WHERE table_name = 'workspace_memberships'
                            AND column_name = 'workspace_role_id'
                        )
                    """)

                    if not ws_col_exists:
                        await conn.execute("""
                            ALTER TABLE workspace_memberships
                            RENAME COLUMN role_id TO workspace_role_id
                        """)
                        print("[OK] Renamed role_id to workspace_role_id in workspace_memberships")

                        # Add FK to workspace_roles
                        await conn.execute("""
                            ALTER TABLE workspace_memberships
                            ADD CONSTRAINT workspace_memberships_workspace_role_id_fkey
                            FOREIGN KEY (workspace_role_id)
                            REFERENCES workspace_roles(id)
                            ON DELETE SET NULL
                        """)
                        print("[OK] Added FK to workspace_roles table")
        except Exception as e:
            print(f"[WARNING] Could not update workspace_memberships: {e}")
            print("This is OK if workspace_memberships doesn't exist or is already updated")

        # Drop tables in correct order (respecting foreign keys)
        print("\nDropping legacy tables...")

        # 1. Drop role_permissions (has FKs to both roles and permissions)
        if 'role_permissions' in existing_tables:
            await conn.execute("DROP TABLE IF EXISTS role_permissions CASCADE")
            print("[OK] Dropped role_permissions table")

        # 2. Drop permissions
        if 'permissions' in existing_tables:
            await conn.execute("DROP TABLE IF EXISTS permissions CASCADE")
            print("[OK] Dropped permissions table")

        # 3. Drop roles
        if 'roles' in existing_tables:
            await conn.execute("DROP TABLE IF EXISTS roles CASCADE")
            print("[OK] Dropped roles table")

        print("\n" + "=" * 60)
        print("[SUCCESS] Legacy tables cleanup complete!")
        print("=" * 60)
        print("\nCurrent Architecture:")
        print("  ✅ workspace_roles (workspace-specific role instances)")
        print("  ✅ master_permission_menu (system permissions)")
        print("  ✅ role_permission_menu_mapping (role-permission links)")
        print("\nRemoved:")
        print("  ❌ roles (legacy)")
        print("  ❌ permissions (legacy)")
        print("  ❌ role_permissions (legacy)")
        print("=" * 60)

    finally:
        await conn.close()

if __name__ == "__main__":
    asyncio.run(migrate())
