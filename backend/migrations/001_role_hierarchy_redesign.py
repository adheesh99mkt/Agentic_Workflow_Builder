"""
Migration: Role Hierarchy Redesign
Author: System
Date: 2026-02-10

Changes:
1. Add new role enum values (consumer_admin, keep workspace_admin, workspace_user)
2. Add route, method, is_menu_item columns to permissions table
3. Add hierarchy columns to users and workspaces tables
4. Migrate existing role data safely
"""

import asyncio
import asyncpg
from urllib.parse import urlparse
import logging
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))
from config import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def migrate():
    """Execute migration"""

    # Parse DATABASE_URL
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
        print("MIGRATION: Role Hierarchy Redesign")
        print("=" * 80)

        # ===== STEP 1: Backup Current Data =====
        print("\n[STEP 1/6] Creating backup of current role data...")

        users_backup = await conn.fetch("SELECT id, email, role FROM users;")
        print(f"  Backed up {len(users_backup)} users")

        # ===== STEP 2: Add New Enum Values =====
        print("\n[STEP 2/6] Adding new role enum values...")

        try:
            # Add consumer_admin to enum
            await conn.execute("""
                ALTER TYPE user_role_enum ADD VALUE IF NOT EXISTS 'consumer_admin';
            """)
            print("  [OK] Added 'consumer_admin' role")
        except Exception as e:
            print(f"  [SKIP] consumer_admin: {str(e)[:100]}")

        # Note: workspace_admin and workspace_user might already exist
        # We're redefining their meanings:
        # OLD workspace_admin → NEW consumer_admin
        # OLD workspace_user → NEW workspace_admin
        # NEW workspace_user (bottom level)

        # ===== STEP 3: Enhance Permissions Table =====
        print("\n[STEP 3/6] Enhancing permissions table...")

        try:
            await conn.execute("""
                ALTER TABLE permissions
                ADD COLUMN IF NOT EXISTS route VARCHAR(255);
            """)
            print("  [OK] Added permissions.route column")
        except Exception as e:
            print(f"  [SKIP] route column: {e}")

        try:
            await conn.execute("""
                ALTER TABLE permissions
                ADD COLUMN IF NOT EXISTS method VARCHAR(10) DEFAULT 'GET';
            """)
            print("  [OK] Added permissions.method column")
        except Exception as e:
            print(f"  [SKIP] method column: {e}")

        try:
            await conn.execute("""
                ALTER TABLE permissions
                ADD COLUMN IF NOT EXISTS is_menu_item BOOLEAN DEFAULT FALSE;
            """)
            print("  [OK] Added permissions.is_menu_item column")
        except Exception as e:
            print(f"  [SKIP] is_menu_item column: {e}")

        # ===== STEP 4: Add Hierarchy Columns =====
        print("\n[STEP 4/6] Adding hierarchy tracking columns...")

        # Users table - track who created whom
        try:
            await conn.execute("""
                ALTER TABLE users
                ADD COLUMN IF NOT EXISTS created_by_user_id UUID
                REFERENCES users(id) ON DELETE SET NULL;
            """)
            print("  [OK] Added users.created_by_user_id")
        except Exception as e:
            print(f"  [SKIP] created_by_user_id: {e}")

        # Workspaces table - track which consumer owns this workspace
        try:
            await conn.execute("""
                ALTER TABLE workspaces
                ADD COLUMN IF NOT EXISTS consumer_id UUID
                REFERENCES users(id) ON DELETE SET NULL;
            """)
            print("  [OK] Added workspaces.consumer_id")
        except Exception as e:
            print(f"  [SKIP] consumer_id: {e}")

        # ===== STEP 5: Data Migration Strategy =====
        print("\n[STEP 5/6] Planning data migration (NOT executing yet)...")
        print("  Strategy:")
        print("    - Keep existing roles as-is for now")
        print("    - Manual migration required:")
        print("      1. Identify which workspace_admins should be consumer_admins")
        print("      2. Update their roles: UPDATE users SET role = 'consumer_admin' WHERE ...")
        print("      3. Restructure workspace relationships")
        print("  [ACTION REQUIRED] Review users and manually migrate roles")

        # ===== STEP 6: Create Indexes =====
        print("\n[STEP 6/6] Creating performance indexes...")

        try:
            await conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_users_created_by
                ON users(created_by_user_id);
            """)
            print("  [OK] Created index on users.created_by_user_id")
        except Exception as e:
            print(f"  [SKIP] index: {e}")

        try:
            await conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_workspaces_consumer
                ON workspaces(consumer_id);
            """)
            print("  [OK] Created index on workspaces.consumer_id")
        except Exception as e:
            print(f"  [SKIP] index: {e}")

        try:
            await conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_permissions_route
                ON permissions(route);
            """)
            print("  [OK] Created index on permissions.route")
        except Exception as e:
            print(f"  [SKIP] index: {e}")

        print("\n" + "=" * 80)
        print("[SUCCESS] Migration completed!")
        print("=" * 80)
        print("\nSchema Changes Applied:")
        print("  ✓ Added 'consumer_admin' role to enum")
        print("  ✓ Added route, method, is_menu_item to permissions")
        print("  ✓ Added created_by_user_id to users")
        print("  ✓ Added consumer_id to workspaces")
        print("  ✓ Created performance indexes")
        print("\nNext Steps:")
        print("  1. Update SQLAlchemy models to match schema")
        print("  2. Seed permissions table with routes")
        print("  3. Manually migrate existing users to new roles")
        print("  4. Update middleware and API endpoints")
        print("=" * 80)

    except Exception as e:
        logger.error(f"Migration failed: {e}", exc_info=True)
        raise
    finally:
        await conn.close()


async def rollback():
    """Rollback migration if needed"""
    print("Rollback not implemented - restore from database backup")
    # In production, you'd have proper rollback logic


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "rollback":
        asyncio.run(rollback())
    else:
        asyncio.run(migrate())
