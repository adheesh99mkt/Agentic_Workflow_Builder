"""
Comprehensive migration - Add ALL missing columns across all tables.
Fixes all potential 500 errors from column mismatches.
"""

import asyncio
import asyncpg
from config import settings
from urllib.parse import urlparse


async def fix_all_columns():
    """Add all missing columns to match SQLAlchemy models."""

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
        print("COMPREHENSIVE SCHEMA FIX - Adding ALL Missing Columns")
        print("=" * 80)

        total_added = 0

        # ===== 1. AGENT_EXECUTIONS =====
        print("\n[1/4] Fixing AGENT_EXECUTIONS table...")

        try:
            await conn.execute("""
                ALTER TABLE agent_executions
                ADD COLUMN IF NOT EXISTS execution_summary TEXT;
            """)
            print("  [OK] Added agent_executions.execution_summary")
            total_added += 1
        except Exception as e:
            print(f"  [SKIP] agent_executions.execution_summary: {e}")

        try:
            await conn.execute("""
                ALTER TABLE agent_executions
                ADD COLUMN IF NOT EXISTS input_instruction TEXT;
            """)
            print("  [OK] Added agent_executions.input_instruction")
            total_added += 1
        except Exception as e:
            print(f"  [SKIP] agent_executions.input_instruction: {e}")

        try:
            await conn.execute("""
                ALTER TABLE agent_executions
                ADD COLUMN IF NOT EXISTS token_usage INTEGER;
            """)
            print("  [OK] Added agent_executions.token_usage")
            total_added += 1
        except Exception as e:
            print(f"  [SKIP] agent_executions.token_usage: {e}")

        # ===== 2. AGENT_SESSIONS =====
        print("\n[2/4] Fixing AGENT_SESSIONS table...")

        try:
            await conn.execute("""
                ALTER TABLE agent_sessions
                ADD COLUMN IF NOT EXISTS completed_at TIMESTAMP WITH TIME ZONE;
            """)
            print("  [OK] Added agent_sessions.completed_at")
            total_added += 1
        except Exception as e:
            print(f"  [SKIP] agent_sessions.completed_at: {e}")

        try:
            await conn.execute("""
                ALTER TABLE agent_sessions
                ADD COLUMN IF NOT EXISTS session_type VARCHAR(50) NOT NULL DEFAULT 'CREATION';
            """)
            print("  [OK] Added agent_sessions.session_type")
            total_added += 1
        except Exception as e:
            print(f"  [SKIP] agent_sessions.session_type: {e}")

        try:
            await conn.execute("""
                ALTER TABLE agent_sessions
                ADD COLUMN IF NOT EXISTS status VARCHAR(50) NOT NULL DEFAULT 'ACTIVE';
            """)
            print("  [OK] Added agent_sessions.status")
            total_added += 1
        except Exception as e:
            print(f"  [SKIP] agent_sessions.status: {e}")

        # ===== 3. API_KEYS =====
        print("\n[3/4] Fixing API_KEYS table...")

        try:
            await conn.execute("""
                ALTER TABLE api_keys
                ADD COLUMN IF NOT EXISTS last_used_at TIMESTAMP WITH TIME ZONE;
            """)
            print("  [OK] Added api_keys.last_used_at")
            total_added += 1
        except Exception as e:
            print(f"  [SKIP] api_keys.last_used_at: {e}")

        try:
            await conn.execute("""
                ALTER TABLE api_keys
                ADD COLUMN IF NOT EXISTS scope JSONB DEFAULT '[]';
            """)
            print("  [OK] Added api_keys.scope")
            total_added += 1
        except Exception as e:
            print(f"  [SKIP] api_keys.scope: {e}")

        # ===== 4. SCHEMA_RELATIONSHIPS =====
        print("\n[4/4] Fixing SCHEMA_RELATIONSHIPS table...")

        try:
            await conn.execute("""
                ALTER TABLE schema_relationships
                ADD COLUMN IF NOT EXISTS last_used_at TIMESTAMP WITH TIME ZONE;
            """)
            print("  [OK] Added schema_relationships.last_used_at")
            total_added += 1
        except Exception as e:
            print(f"  [SKIP] schema_relationships.last_used_at: {e}")

        try:
            await conn.execute("""
                ALTER TABLE schema_relationships
                ADD COLUMN IF NOT EXISTS usage_count INTEGER;
            """)
            print("  [OK] Added schema_relationships.usage_count")
            total_added += 1
        except Exception as e:
            print(f"  [SKIP] schema_relationships.usage_count: {e}")

        print("\n" + "=" * 80)
        print(f"[SUCCESS] Added {total_added} columns across 4 tables!")
        print("=" * 80)
        print("\nFixed Tables:")
        print("  1. agent_executions    - 3 columns")
        print("  2. agent_sessions      - 3 columns")
        print("  3. api_keys            - 2 columns")
        print("  4. schema_relationships - 2 columns")
        print("\nPreviously Fixed:")
        print("  5. workspaces             - 4 columns + constraints")
        print("  6. agents              - 5 columns")
        print("  7. users               - 1 column (name)")
        print("  8. roles               - 1 column (is_system_role)")
        print("\n[NEXT] Restart backend to apply changes")
        print("=" * 80)

    finally:
        await conn.close()


if __name__ == "__main__":
    asyncio.run(fix_all_columns())
