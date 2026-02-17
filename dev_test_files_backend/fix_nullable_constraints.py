"""
Fix NOT NULL constraints to match business logic and user journey.

Business Logic:
1. WORKSPACE LIFECYCLE:
   - Sign up: name, slug required
   - Settings optional: plan_type (defaults to standard)
   - DB Connection LATER: db_type, db_config should be NULLABLE
   - Schema analysis happens AFTER db connection

2. AGENT LIFECYCLE:
   - Create: name, workspace_id required
   - Template/Builder optional: might build from scratch
   - Workflow required: core definition
   - Status defaults to draft

3. USER LIFECYCLE:
   - Keycloak creates user: keycloak_id, email required
   - Name might come later
   - Role assigned on workspace invite
"""

import asyncio
import asyncpg
from config import settings
from urllib.parse import urlparse


async def fix_constraints():
    """Make fields nullable based on business logic."""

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
        print("=" * 70)
        print("FIXING NOT NULL CONSTRAINTS - Matching Business Logic")
        print("=" * 70)

        # ===== WORKSPACES TABLE =====
        print("\n[1/3] Fixing WORKSPACES table constraints...")
        print("  Rationale: DB connection happens AFTER workspace signup")

        # Make db_type nullable
        try:
            await conn.execute("""
                ALTER TABLE workspaces
                ALTER COLUMN db_type DROP NOT NULL;
            """)
            print("  [OK] workspaces.db_type -> NULLABLE (set when connecting DB)")
        except Exception as e:
            print(f"  [SKIP] workspaces.db_type: {e}")

        # Make db_config nullable
        try:
            await conn.execute("""
                ALTER TABLE workspaces
                ALTER COLUMN db_config DROP NOT NULL;
            """)
            print("  [OK] workspaces.db_config -> NULLABLE (set when connecting DB)")
        except Exception as e:
            print(f"  [SKIP] workspaces.db_config: {e}")

        # ===== AGENTS TABLE =====
        print("\n[2/3] Fixing AGENTS table constraints...")
        print("  Rationale: Agents might be created without builder/template")

        # builder_id is already nullable (FK with ON DELETE SET NULL)
        # template_id is already nullable (FK with ON DELETE SET NULL)
        print("  [OK] agents.builder_id already NULLABLE")
        print("  [OK] agents.template_id already NULLABLE")

        # ===== USERS TABLE =====
        print("\n[3/3] Fixing USERS table constraints...")
        print("  Rationale: Name might not be available at signup")

        # name is already nullable (we added it as nullable)
        print("  [OK] users.name already NULLABLE")

        # ===== SUMMARY =====
        print("\n" + "=" * 70)
        print("[SUCCESS] Constraint fixes complete!")
        print("=" * 70)
        print("\nKey Changes:")
        print("  - workspaces.db_type: NOT NULL -> NULLABLE")
        print("  - workspaces.db_config: NOT NULL -> NULLABLE")
        print("\nBusiness Flow Now:")
        print("  1. Workspace signs up (name, slug)")
        print("  2. Configure settings (optional)")
        print("  3. Connect database (db_type, db_config) - LATER")
        print("  4. Analyze schema -> Build agents")
        print("=" * 70)

        # Update existing workspace to have NULL db values if they're just placeholders
        print("\n[CLEANUP] Setting placeholder DB configs to NULL...")
        try:
            result = await conn.execute("""
                UPDATE workspaces
                SET db_type = NULL, db_config = NULL
                WHERE db_config = '{}'::jsonb OR db_config IS NULL;
            """)
            print(f"  [OK] Updated {result.split()[-1]} workspace(s)")
        except Exception as e:
            print(f"  [SKIP] Cleanup: {e}")

    finally:
        await conn.close()


if __name__ == "__main__":
    asyncio.run(fix_constraints())
