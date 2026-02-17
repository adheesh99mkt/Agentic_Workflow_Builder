"""
Migration: UUID-Based Role Architecture
Author: System
Date: 2026-02-10

Converts from enum-based roles to UUID-based role tables.

Changes:
1. Create master_roles table (4 system roles + custom roles)
2. Create master_permission_menu table (24 permissions with URLs)
3. Create role_permission_menu_mapping table (many-to-many)
4. Migrate users.role (enum) to users.role_id (UUID FK)
5. Seed default roles, permissions, and mappings
"""

import asyncio
import asyncpg
from urllib.parse import urlparse
import sys
from pathlib import Path

# Add parent directory to path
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
        print("MIGRATION: UUID-Based Role Architecture")
        print("=" * 80)

        # ===== STEP 1: Create master_roles Table =====
        print("\n[STEP 1/9] Creating master_roles table...")

        await conn.execute("""
            CREATE TABLE IF NOT EXISTS master_roles (
                id UUID PRIMARY KEY,
                name VARCHAR(100) UNIQUE NOT NULL,
                display_name VARCHAR(100) NOT NULL,
                description TEXT,
                keycloak_role_name VARCHAR(100) UNIQUE NOT NULL,
                is_system_role BOOLEAN DEFAULT FALSE,
                hierarchy_level INTEGER NOT NULL,
                workspace_id UUID REFERENCES workspaces(id) ON DELETE CASCADE,
                created_by_user_id UUID,
                created_at TIMESTAMPTZ DEFAULT NOW(),
                updated_at TIMESTAMPTZ DEFAULT NOW()
            );
        """)
        print("  [OK] Created master_roles table")

        # Create indexes
        await conn.execute("CREATE INDEX IF NOT EXISTS idx_master_roles_workspace ON master_roles(workspace_id);")
        await conn.execute("CREATE INDEX IF NOT EXISTS idx_master_roles_hierarchy ON master_roles(hierarchy_level);")
        await conn.execute("CREATE INDEX IF NOT EXISTS idx_master_roles_keycloak ON master_roles(keycloak_role_name);")
        print("  [OK] Created indexes on master_roles")

        # ===== STEP 2: Create master_permission_menu Table =====
        print("\n[STEP 2/9] Creating master_permission_menu table...")

        await conn.execute("""
            CREATE TABLE IF NOT EXISTS master_permission_menu (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                name VARCHAR(100) UNIQUE NOT NULL,
                display_name VARCHAR(100) NOT NULL,
                description TEXT,
                menu_category VARCHAR(50),
                url_pattern TEXT NOT NULL,
                http_method VARCHAR(10) DEFAULT 'GET',
                is_menu_item BOOLEAN DEFAULT FALSE,
                icon VARCHAR(50),
                sort_order INTEGER DEFAULT 0,
                parent_menu_id UUID REFERENCES master_permission_menu(id) ON DELETE CASCADE,
                created_at TIMESTAMPTZ DEFAULT NOW(),
                updated_at TIMESTAMPTZ DEFAULT NOW()
            );
        """)
        print("  [OK] Created master_permission_menu table")

        # Create indexes
        await conn.execute("CREATE INDEX IF NOT EXISTS idx_permission_menu_category ON master_permission_menu(menu_category);")
        await conn.execute("CREATE INDEX IF NOT EXISTS idx_permission_menu_parent ON master_permission_menu(parent_menu_id);")
        await conn.execute("CREATE INDEX IF NOT EXISTS idx_permission_menu_is_menu_item ON master_permission_menu(is_menu_item);")
        print("  [OK] Created indexes on master_permission_menu")

        # ===== STEP 3: Create role_permission_menu_mapping Table =====
        print("\n[STEP 3/9] Creating role_permission_menu_mapping table...")

        await conn.execute("""
            CREATE TABLE IF NOT EXISTS role_permission_menu_mapping (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                role_id UUID NOT NULL REFERENCES master_roles(id) ON DELETE CASCADE,
                permission_id UUID NOT NULL REFERENCES master_permission_menu(id) ON DELETE CASCADE,
                created_at TIMESTAMPTZ DEFAULT NOW(),
                UNIQUE(role_id, permission_id)
            );
        """)
        print("  [OK] Created role_permission_menu_mapping table")

        # Create indexes
        await conn.execute("CREATE INDEX IF NOT EXISTS idx_role_permission_mapping_role ON role_permission_menu_mapping(role_id);")
        await conn.execute("CREATE INDEX IF NOT EXISTS idx_role_permission_mapping_permission ON role_permission_menu_mapping(permission_id);")
        print("  [OK] Created indexes on role_permission_menu_mapping")

        # ===== STEP 4: Seed System Roles =====
        print("\n[STEP 4/9] Seeding 4 system roles...")

        roles_data = [
            (SYSTEM_ROLE_IDS['platform_admin'], 'platform_admin', 'Platform Admin',
             'Agent Builder platform owners - full system access', 'platform_admin', True, 1),
            (SYSTEM_ROLE_IDS['consumer_admin'], 'consumer_admin', 'Consumer Admin',
             'App integrators - manage their workspaces and users', 'consumer_admin', True, 2),
            (SYSTEM_ROLE_IDS['workspace_admin'], 'workspace_admin', 'Workspace Admin',
             'Business owners - manage their employees and agents', 'workspace_admin', True, 3),
            (SYSTEM_ROLE_IDS['workspace_user'], 'workspace_user', 'Workspace User',
             'Employees - execute agents and view data', 'workspace_user', True, 4)
        ]

        for role_id, name, display_name, description, keycloak_name, is_system, hierarchy in roles_data:
            await conn.execute("""
                INSERT INTO master_roles (id, name, display_name, description, keycloak_role_name, is_system_role, hierarchy_level, workspace_id)
                VALUES ($1, $2, $3, $4, $5, $6, $7, NULL)
                ON CONFLICT (id) DO NOTHING;
            """, role_id, name, display_name, description, keycloak_name, is_system, hierarchy)

        print(f"  [OK] Seeded 4 system roles")

        # ===== STEP 5: Seed Permissions =====
        print("\n[STEP 5/9] Seeding 24 permissions...")

        permissions_data = [
            # Consumers
            ('view_consumers', 'View Consumers', 'View list of all consumers', 'management', '/api/v1/consumers', 'GET', True, 'UsersIcon', 1),
            ('manage_consumers', 'Manage Consumers', 'Create, update, delete consumers', 'management', '/api/v1/consumers/*', 'ALL', False, None, 2),

            # Workspaces
            ('view_workspaces', 'View Workspaces', 'View list of workspaces', 'management', '/api/v1/workspaces', 'GET', True, 'BuildingIcon', 3),
            ('manage_workspaces', 'Manage Workspaces', 'Create, update, delete workspaces', 'management', '/api/v1/workspaces/*', 'ALL', False, None, 4),

            # Users
            ('view_users', 'View Users', 'View users', 'management', '/api/v1/users', 'GET', True, 'UserIcon', 5),
            ('manage_users', 'Manage Users', 'Invite, update, remove users', 'management', '/api/v1/users/*', 'ALL', False, None, 6),
            ('manage_user_permissions', 'Manage User Permissions', 'Assign custom permissions', 'management', '/api/v1/users/*/permissions', 'PUT', False, None, 7),

            # Invitations
            ('invite_consumer', 'Invite Consumer', 'Invite new consumer admin', 'management', '/api/v1/invitations/consumer', 'POST', False, None, 8),
            ('invite_workspace_admin', 'Invite Workspace Admin', 'Invite new workspace admin', 'management', '/api/v1/invitations/workspace', 'POST', False, None, 9),
            ('invite_workspace_user', 'Invite Workspace User', 'Invite new workspace user', 'management', '/api/v1/invitations/user', 'POST', False, None, 10),

            # Agents
            ('view_agents', 'View Agents', 'View AI agents', 'agents', '/api/v1/agents', 'GET', True, 'BotIcon', 11),
            ('create_agent', 'Create Agent', 'Create new AI agent', 'agents', '/api/v1/agents', 'POST', False, None, 12),
            ('update_agent', 'Update Agent', 'Update existing AI agent', 'agents', '/api/v1/agents/*', 'PUT', False, None, 13),
            ('delete_agent', 'Delete Agent', 'Delete AI agent', 'agents', '/api/v1/agents/*', 'DELETE', False, None, 14),
            ('execute_agent', 'Execute Agent', 'Execute/run AI agent', 'agents', '/api/v1/agents/*/execute', 'POST', False, None, 15),

            # Templates
            ('view_templates', 'View Templates', 'View agent templates', 'agents', '/api/v1/templates', 'GET', True, 'TemplateIcon', 16),
            ('manage_templates', 'Manage Templates', 'Create, update, delete templates', 'agents', '/api/v1/templates/*', 'ALL', False, None, 17),

            # Schemas
            ('view_schemas', 'View Schemas', 'View database schemas', 'agents', '/api/v1/schema/*', 'GET', True, 'DatabaseIcon', 18),
            ('analyze_schema', 'Analyze Schema', 'Analyze and introspect schema', 'agents', '/api/v1/schema/analyze', 'POST', False, None, 19),

            # Executions
            ('view_executions', 'View Executions', 'View agent execution history', 'analytics', '/api/v1/executions', 'GET', True, 'HistoryIcon', 20),

            # Analytics
            ('view_analytics', 'View Analytics', 'View analytics and reports', 'analytics', '/api/v1/analytics', 'GET', True, 'ChartIcon', 21),

            # Monitoring
            ('view_monitoring', 'View Monitoring', 'View system monitoring', 'analytics', '/api/v1/monitoring', 'GET', True, 'MonitorIcon', 22),

            # Roles
            ('view_roles', 'View Roles', 'View custom roles', 'settings', '/api/v1/roles', 'GET', False, None, 23),
            ('manage_roles', 'Manage Roles', 'Create and manage custom roles', 'settings', '/api/v1/roles/*', 'ALL', False, None, 24),
        ]

        permission_ids = {}
        for perm_data in permissions_data:
            name, display_name, description, category, url, method, is_menu, icon, sort_order = perm_data

            perm_id = await conn.fetchval("""
                INSERT INTO master_permission_menu (name, display_name, description, menu_category, url_pattern, http_method, is_menu_item, icon, sort_order)
                VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9)
                ON CONFLICT (name) DO UPDATE SET updated_at = NOW()
                RETURNING id;
            """, name, display_name, description, category, url, method, is_menu, icon, sort_order)

            permission_ids[name] = perm_id

        print(f"  [OK] Seeded 24 permissions")

        # ===== STEP 6: Create Role-Permission Mappings =====
        print("\n[STEP 6/9] Creating role-permission mappings...")

        # Platform Admin - ALL permissions
        all_perm_names = list(permission_ids.keys())
        for perm_name in all_perm_names:
            await conn.execute("""
                INSERT INTO role_permission_menu_mapping (role_id, permission_id)
                VALUES ($1, $2)
                ON CONFLICT (role_id, permission_id) DO NOTHING;
            """, SYSTEM_ROLE_IDS['platform_admin'], permission_ids[perm_name])
        print(f"  [OK] Mapped 24 permissions to platform_admin")

        # Consumer Admin - 20 permissions (excludes consumer management, monitoring)
        consumer_admin_perms = [p for p in all_perm_names if p not in ['view_consumers', 'manage_consumers', 'invite_consumer', 'view_monitoring']]
        for perm_name in consumer_admin_perms:
            await conn.execute("""
                INSERT INTO role_permission_menu_mapping (role_id, permission_id)
                VALUES ($1, $2)
                ON CONFLICT (role_id, permission_id) DO NOTHING;
            """, SYSTEM_ROLE_IDS['consumer_admin'], permission_ids[perm_name])
        print(f"  [OK] Mapped 20 permissions to consumer_admin")

        # Workspace Admin - 17 permissions
        workspace_admin_perms = [
            'view_users', 'manage_users', 'manage_user_permissions',
            'invite_workspace_user',
            'view_agents', 'create_agent', 'update_agent', 'delete_agent', 'execute_agent',
            'view_templates', 'manage_templates',
            'view_schemas', 'analyze_schema',
            'view_executions',
            'view_analytics',
            'view_roles', 'manage_roles'
        ]
        for perm_name in workspace_admin_perms:
            await conn.execute("""
                INSERT INTO role_permission_menu_mapping (role_id, permission_id)
                VALUES ($1, $2)
                ON CONFLICT (role_id, permission_id) DO NOTHING;
            """, SYSTEM_ROLE_IDS['workspace_admin'], permission_ids[perm_name])
        print(f"  [OK] Mapped 17 permissions to workspace_admin")

        # Workspace User - 4 permissions
        workspace_user_perms = ['view_agents', 'execute_agent', 'view_schemas', 'view_executions']
        for perm_name in workspace_user_perms:
            await conn.execute("""
                INSERT INTO role_permission_menu_mapping (role_id, permission_id)
                VALUES ($1, $2)
                ON CONFLICT (role_id, permission_id) DO NOTHING;
            """, SYSTEM_ROLE_IDS['workspace_user'], permission_ids[perm_name])
        print(f"  [OK] Mapped 4 permissions to workspace_user")

        # ===== STEP 7: Add role_id Column to Users =====
        print("\n[STEP 7/9] Adding role_id column to users table...")

        await conn.execute("""
            ALTER TABLE users ADD COLUMN IF NOT EXISTS role_id UUID;
        """)
        print("  [OK] Added users.role_id column")

        # ===== STEP 8: Migrate Existing Users =====
        print("\n[STEP 8/9] Migrating existing users to UUID roles...")

        # Get count before migration
        user_count = await conn.fetchval("SELECT COUNT(*) FROM users WHERE role IS NOT NULL;")
        print(f"  Found {user_count} users to migrate")

        # Migrate each role
        role_mapping = {
            'platform_admin': SYSTEM_ROLE_IDS['platform_admin'],
            'consumer_admin': SYSTEM_ROLE_IDS['consumer_admin'],
            'workspace_admin': SYSTEM_ROLE_IDS['workspace_admin'],
            'workspace_user': SYSTEM_ROLE_IDS['workspace_user'],
        }

        for role_name, role_uuid in role_mapping.items():
            updated = await conn.execute(f"""
                UPDATE users SET role_id = '{role_uuid}'
                WHERE role = '{role_name}' AND role_id IS NULL;
            """)
            print(f"  [OK] Migrated users with role '{role_name}'")

        # Verify all users migrated
        unmigrated = await conn.fetchval("SELECT COUNT(*) FROM users WHERE role_id IS NULL;")
        if unmigrated > 0:
            print(f"  [WARN] {unmigrated} users not migrated (check for legacy roles)")
        else:
            print(f"  [OK] All {user_count} users migrated successfully")

        # ===== STEP 9: Finalize Schema Changes =====
        print("\n[STEP 9/9] Finalizing schema changes...")

        # Make role_id NOT NULL
        await conn.execute("ALTER TABLE users ALTER COLUMN role_id SET NOT NULL;")
        print("  [OK] Made users.role_id NOT NULL")

        # Add foreign key constraint
        await conn.execute("""
            ALTER TABLE users
            ADD CONSTRAINT fk_users_role
            FOREIGN KEY (role_id) REFERENCES master_roles(id) ON DELETE RESTRICT;
        """)
        print("  [OK] Added foreign key constraint")

        # Create index
        await conn.execute("CREATE INDEX IF NOT EXISTS idx_users_role ON users(role_id);")
        print("  [OK] Created index on users.role_id")

        # Add foreign key for created_by_user_id in master_roles (deferred)
        await conn.execute("""
            ALTER TABLE master_roles
            ADD CONSTRAINT fk_master_roles_created_by
            FOREIGN KEY (created_by_user_id) REFERENCES users(id) ON DELETE SET NULL;
        """)
        print("  [OK] Added foreign key for master_roles.created_by_user_id")

        # Drop old role enum column (OPTIONAL - uncomment if you want to remove it)
        # await conn.execute("ALTER TABLE users DROP COLUMN IF EXISTS role;")
        # print("  [OK] Dropped old users.role enum column")

        print("\n" + "=" * 80)
        print("[SUCCESS] UUID-Based Role Architecture Migration Completed!")
        print("=" * 80)
        print("\nDatabase Changes:")
        print("  [OK] Created master_roles table with 4 system roles")
        print("  [OK] Created master_permission_menu table with 24 permissions")
        print("  [OK] Created role_permission_menu_mapping table")
        print(f"  [OK] Migrated {user_count} users to UUID-based roles")
        print("  [OK] Added users.role_id foreign key")
        print("\nRole-Permission Mappings:")
        print("  - platform_admin: 24 permissions")
        print("  - consumer_admin: 20 permissions")
        print("  - workspace_admin: 17 permissions")
        print("  - workspace_user: 4 permissions")
        print("\nNext Steps:")
        print("  1. Update SQLAlchemy models to use UUID role_id")
        print("  2. Update middleware to query master_roles tables")
        print("  3. Update signup endpoint for all roles")
        print("  4. Test role visibility scoping")
        print("  5. Test permission checking")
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
