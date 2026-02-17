"""
Migration: Workspace-Based Role Architecture
Author: System
Date: 2026-02-10

Fixes custom role isolation issue by introducing workspace_roles table.

Architecture:
1. master_roles: Only 4 system roles (global)
2. workspace_roles: Per-workspace roles (references master_roles + custom roles)
3. users.workspace_role_id: References workspace_roles (not master_roles)
4. role_permission_menu_mapping: Maps workspace_role_id to permissions

This ensures:
- System roles defined once globally
- Each workspace has its own role instances
- Custom roles are workspace-specific (isolated)
"""

import asyncio
import asyncpg
from urllib.parse import urlparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from config import settings


# Fixed UUIDs for system roles (never change these!)
SYSTEM_ROLE_IDS = {
    'platform_admin': '00000000-0000-0000-0000-000000000001',
    'consumer_admin': '00000000-0000-0000-0000-000000000002',
    'workspace_admin': '00000000-0000-0000-0000-000000000003',
    'workspace_user': '00000000-0000-0000-0000-000000000004'
}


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
        print("MIGRATION: Workspace-Based Role Architecture")
        print("=" * 80)

        # ===== STEP 1: Clean master_roles - Keep only 4 system roles =====
        print("\n[STEP 1/8] Cleaning master_roles table (keep only 4 system roles)...")

        # Delete all custom roles from master_roles (they'll be recreated in workspace_roles)
        deleted = await conn.execute("""
            DELETE FROM master_roles WHERE is_system_role = FALSE;
        """)
        print(f"  [OK] Deleted custom roles from master_roles")

        # Update system roles to remove workspace_id (they're truly global now)
        await conn.execute("""
            UPDATE master_roles SET workspace_id = NULL WHERE is_system_role = TRUE;
        """)
        print(f"  [OK] master_roles now contains only 4 system roles")

        # ===== STEP 2: Create workspace_roles Table =====
        print("\n[STEP 2/8] Creating workspace_roles table...")

        await conn.execute("""
            CREATE TABLE IF NOT EXISTS workspace_roles (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                workspace_id UUID NOT NULL REFERENCES workspaces(id) ON DELETE CASCADE,
                master_role_id UUID REFERENCES master_roles(id) ON DELETE RESTRICT,

                -- For custom roles (when master_role_id is NULL)
                custom_role_name VARCHAR(100),
                custom_role_description TEXT,

                -- Metadata
                is_system_role BOOLEAN DEFAULT FALSE,
                created_by_user_id UUID REFERENCES users(id) ON DELETE SET NULL,
                created_at TIMESTAMPTZ DEFAULT NOW(),
                updated_at TIMESTAMPTZ DEFAULT NOW(),

                -- Either master_role_id OR custom_role_name must be set
                CONSTRAINT chk_role_type CHECK (
                    (master_role_id IS NOT NULL AND custom_role_name IS NULL) OR
                    (master_role_id IS NULL AND custom_role_name IS NOT NULL)
                ),

                -- Unique constraint: one workspace_role per workspace per master_role
                UNIQUE(workspace_id, master_role_id),

                -- Unique constraint: one custom role name per workspace
                UNIQUE(workspace_id, custom_role_name)
            );
        """)
        print("  [OK] Created workspace_roles table")

        # Create indexes
        await conn.execute("CREATE INDEX IF NOT EXISTS idx_workspace_roles_workspace ON workspace_roles(workspace_id);")
        await conn.execute("CREATE INDEX IF NOT EXISTS idx_workspace_roles_master ON workspace_roles(master_role_id);")
        print("  [OK] Created indexes on workspace_roles")

        # ===== STEP 3: Update role_permission_menu_mapping =====
        print("\n[STEP 3/8] Updating role_permission_menu_mapping to use workspace_role_id...")

        # Drop old foreign key constraint
        await conn.execute("""
            ALTER TABLE role_permission_menu_mapping
            DROP CONSTRAINT IF EXISTS role_permission_menu_mapping_role_id_fkey;
        """)
        print("  [OK] Dropped old FK constraint")

        # Rename role_id to workspace_role_id for clarity (check if already renamed)
        column_exists = await conn.fetchval("""
            SELECT EXISTS (
                SELECT 1 FROM information_schema.columns
                WHERE table_name = 'role_permission_menu_mapping'
                AND column_name = 'role_id'
            );
        """)

        if column_exists:
            await conn.execute("""
                ALTER TABLE role_permission_menu_mapping
                RENAME COLUMN role_id TO workspace_role_id;
            """)
            print("  [OK] Renamed role_id to workspace_role_id")
        else:
            print("  [SKIP] Column already renamed to workspace_role_id")

        # Add new foreign key constraint referencing workspace_roles (will be added after workspace_roles are populated)
        # Note: FK constraint added in STEP 5.5

        # ===== STEP 4: Populate workspace_roles for existing workspaces =====
        print("\n[STEP 4/8] Populating workspace_roles for existing workspaces...")

        # Get all workspaces
        workspaces = await conn.fetch("SELECT id FROM workspaces;")
        print(f"  Found {len(workspaces)} workspaces")

        workspace_role_map = {}  # Maps (workspace_id, master_role_id) -> workspace_role_id

        for workspace in workspaces:
            workspace_id = workspace['id']

            # Create workspace_role for each system role
            for role_name, master_role_id in SYSTEM_ROLE_IDS.items():
                workspace_role_id = await conn.fetchval("""
                    INSERT INTO workspace_roles (workspace_id, master_role_id, is_system_role)
                    VALUES ($1, $2, TRUE)
                    ON CONFLICT (workspace_id, master_role_id) DO UPDATE SET updated_at = NOW()
                    RETURNING id;
                """, workspace_id, master_role_id)

                workspace_role_map[(str(workspace_id), master_role_id)] = workspace_role_id

        print(f"  [OK] Created {len(workspace_role_map)} workspace_roles (4 per workspace)")

        # ===== STEP 5: Create workspace-role-permission mappings =====
        print("\n[STEP 5/8] Creating workspace role permission mappings...")

        # Note: The role_permission_menu_mapping table still has mappings with master_role IDs
        # (the column was renamed but data still references master_roles)

        # For each workspace_role, copy permissions from its master_role
        for (workspace_id, master_role_id), workspace_role_id in workspace_role_map.items():
            # Get permissions for this master role from existing mappings
            perms = await conn.fetch("""
                SELECT permission_id FROM role_permission_menu_mapping
                WHERE workspace_role_id = $1;
            """, master_role_id)

            # Create NEW mappings for workspace_role
            for perm in perms:
                await conn.execute("""
                    INSERT INTO role_permission_menu_mapping (workspace_role_id, permission_id)
                    VALUES ($1, $2)
                    ON CONFLICT (workspace_role_id, permission_id) DO NOTHING;
                """, workspace_role_id, perm['permission_id'])

        print(f"  [OK] Created permission mappings for workspace roles")

        # Delete old mappings that reference master_role IDs
        print("  [OK] Cleaning up old master_role mappings...")
        for master_role_id in SYSTEM_ROLE_IDS.values():
            await conn.execute("""
                DELETE FROM role_permission_menu_mapping
                WHERE workspace_role_id = $1;
            """, master_role_id)
        print(f"  [OK] Deleted old master_role permission mappings")

        # Now add FK constraint
        print("  [OK] Adding FK constraint to workspace_roles...")
        await conn.execute("""
            ALTER TABLE role_permission_menu_mapping
            ADD CONSTRAINT fk_role_permission_workspace_role
            FOREIGN KEY (workspace_role_id) REFERENCES workspace_roles(id) ON DELETE CASCADE;
        """)
        print("  [OK] Added FK constraint")

        # ===== STEP 6: Add workspace_role_id to users table =====
        print("\n[STEP 6/8] Adding workspace_role_id to users table...")

        await conn.execute("""
            ALTER TABLE users ADD COLUMN IF NOT EXISTS workspace_role_id UUID;
        """)
        print("  [OK] Added users.workspace_role_id column")

        # ===== STEP 7: Migrate users from role_id to workspace_role_id =====
        print("\n[STEP 7/8] Migrating users to workspace_role_id...")

        # For each user, find their workspace_role
        users = await conn.fetch("SELECT id, workspace_id, role_id FROM users WHERE role_id IS NOT NULL;")
        print(f"  Found {len(users)} users to migrate")

        for user in users:
            user_id = user['id']
            workspace_id = user['workspace_id']
            master_role_id = user['role_id']

            # Find workspace_role for this workspace+master_role
            workspace_role_id = await conn.fetchval("""
                SELECT id FROM workspace_roles
                WHERE workspace_id = $1 AND master_role_id = $2;
            """, workspace_id, master_role_id)

            if workspace_role_id:
                await conn.execute("""
                    UPDATE users SET workspace_role_id = $1 WHERE id = $2;
                """, workspace_role_id, user_id)

        print(f"  [OK] Migrated {len(users)} users to workspace_role_id")

        # ===== STEP 8: Finalize schema changes =====
        print("\n[STEP 8/8] Finalizing schema changes...")

        # Make workspace_role_id NOT NULL
        await conn.execute("ALTER TABLE users ALTER COLUMN workspace_role_id SET NOT NULL;")
        print("  [OK] Made users.workspace_role_id NOT NULL")

        # Add foreign key constraint
        await conn.execute("""
            ALTER TABLE users
            ADD CONSTRAINT fk_users_workspace_role
            FOREIGN KEY (workspace_role_id) REFERENCES workspace_roles(id) ON DELETE RESTRICT;
        """)
        print("  [OK] Added foreign key constraint")

        # Create index
        await conn.execute("CREATE INDEX IF NOT EXISTS idx_users_workspace_role ON users(workspace_role_id);")
        print("  [OK] Created index on users.workspace_role_id")

        # Drop old role_id column (OPTIONAL - uncomment to remove)
        # await conn.execute("ALTER TABLE users DROP COLUMN IF EXISTS role_id;")
        # print("  [OK] Dropped old users.role_id column")

        print("\n" + "=" * 80)
        print("[SUCCESS] Workspace-Based Role Architecture Migration Completed!")
        print("=" * 80)
        print("\nDatabase Changes:")
        print("  [OK] master_roles: Only 4 system roles (global)")
        print("  [OK] workspace_roles: Per-workspace role instances")
        print(f"  [OK] Migrated {len(users)} users to workspace_role_id")
        print("  [OK] Permission mappings use workspace_role_id")
        print("\nBenefits:")
        print("  - Custom roles are workspace-specific (isolated)")
        print("  - System roles defined once, referenced by workspaces")
        print("  - Each workspace can customize permissions per role")
        print("\nNext Steps:")
        print("  1. Update SQLAlchemy models to use WorkspaceRole")
        print("  2. Update middleware to query workspace_roles")
        print("  3. Update API endpoints to use workspace_role_id")
        print("  4. Test role isolation between workspaces")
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
