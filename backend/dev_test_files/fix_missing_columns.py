"""
Fix missing database columns to match SQLAlchemy models.
Run this to add all missing columns causing 500 errors.
"""

import asyncio
import asyncpg
from config import settings
from urllib.parse import urlparse

async def fix_schema():
    """Add all missing columns to match models."""

    # Parse DATABASE_URL
    # Format: postgresql://user:password@host:port/database
    db_url = settings.database_url.replace("postgresql://", "postgresql://").replace("postgresql+asyncpg://", "postgresql://")
    parsed = urlparse(db_url)

    # Connect directly to PostgreSQL
    conn = await asyncpg.connect(
        host=parsed.hostname,
        port=parsed.port or 5432,
        user=parsed.username,
        password=parsed.password,
        database=parsed.path.lstrip('/')
    )

    try:
        print("=" * 60)
        print("FIXING DATABASE SCHEMA - Adding Missing Columns")
        print("=" * 60)

        # ===== TENANTS TABLE =====
        print("\n[1/2] Fixing TENANTS table...")

        # Add plan_type
        try:
            await conn.execute("""
                ALTER TABLE tenants
                ADD COLUMN IF NOT EXISTS plan_type VARCHAR(50) DEFAULT 'standard';
            """)
            print("  [OK] Added tenants.plan_type")
        except Exception as e:
            print(f"  [FAIL] tenants.plan_type: {e}")

        # Add parent_tenant_id
        try:
            await conn.execute("""
                ALTER TABLE tenants
                ADD COLUMN IF NOT EXISTS parent_tenant_id UUID
                REFERENCES tenants(id) ON DELETE SET NULL;
            """)
            print("  [OK] Added tenants.parent_tenant_id")
        except Exception as e:
            print(f"  [FAIL] tenants.parent_tenant_id: {e}")

        # Add settings
        try:
            await conn.execute("""
                ALTER TABLE tenants
                ADD COLUMN IF NOT EXISTS settings JSONB DEFAULT '{}';
            """)
            print("  [OK] Added tenants.settings")
        except Exception as e:
            print(f"  [FAIL] tenants.settings: {e}")

        # Add mcp_config
        try:
            await conn.execute("""
                ALTER TABLE tenants
                ADD COLUMN IF NOT EXISTS mcp_config JSONB DEFAULT '{}';
            """)
            print("  [OK] Added tenants.mcp_config")
        except Exception as e:
            print(f"  [FAIL] tenants.mcp_config: {e}")

        # ===== AGENTS TABLE =====
        print("\n[2/2] Fixing AGENTS table...")

        # Add builder_id
        try:
            await conn.execute("""
                ALTER TABLE agents
                ADD COLUMN IF NOT EXISTS builder_id UUID
                REFERENCES builders(id) ON DELETE SET NULL;
            """)
            print("  [OK] Added agents.builder_id")
        except Exception as e:
            print(f"  [FAIL] agents.builder_id: {e}")

        # Add template_id
        try:
            await conn.execute("""
                ALTER TABLE agents
                ADD COLUMN IF NOT EXISTS template_id UUID
                REFERENCES templates(id) ON DELETE SET NULL;
            """)
            print("  [OK] Added agents.template_id")
        except Exception as e:
            print(f"  [FAIL] agents.template_id: {e}")

        # Add agent_spec_json
        try:
            await conn.execute("""
                ALTER TABLE agents
                ADD COLUMN IF NOT EXISTS agent_spec_json JSONB;
            """)
            print("  [OK] Added agents.agent_spec_json")
        except Exception as e:
            print(f"  [FAIL] agents.agent_spec_json: {e}")

        # Add version
        try:
            await conn.execute("""
                ALTER TABLE agents
                ADD COLUMN IF NOT EXISTS version INTEGER DEFAULT 1;
            """)
            print("  [OK] Added agents.version")
        except Exception as e:
            print(f"  [FAIL] agents.version: {e}")

        # Add mcp_memory_id
        try:
            await conn.execute("""
                ALTER TABLE agents
                ADD COLUMN IF NOT EXISTS mcp_memory_id TEXT;
            """)
            print("  [OK] Added agents.mcp_memory_id")
        except Exception as e:
            print(f"  [FAIL] agents.mcp_memory_id: {e}")

        print("\n" + "=" * 60)
        print("[SUCCESS] SCHEMA FIX COMPLETE!")
        print("=" * 60)
        print("\nNext steps:")
        print("1. Restart the backend server")
        print("2. Test the endpoints that were failing")
        print("=" * 60)

    finally:
        await conn.close()


if __name__ == "__main__":
    asyncio.run(fix_schema())
