"""
Migration: Remove legacy roles from enum
Author: System
Date: 2026-02-10

Removes workspace_analyst and workspace_viewer from user_role_enum
since they're deleted from Keycloak and no longer used.
"""

import asyncio
import asyncpg
from urllib.parse import urlparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from config import settings

async def migrate():
    """Remove legacy role enum values"""
    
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
        print("REMOVING LEGACY ROLES FROM ENUM")
        print("=" * 60)
        
        # Check if any users still have these roles
        print("\nChecking for users with legacy roles...")
        legacy_users = await conn.fetch("""
            SELECT email, role FROM users 
            WHERE role IN ('workspace_analyst', 'workspace_viewer')
        """)
        
        if legacy_users:
            print(f"\nWARNING: Found {len(legacy_users)} users with legacy roles:")
            for user in legacy_users:
                print(f"  - {user['email']}: {user['role']}")
            
            print("\nMigrating them to workspace_user...")
            await conn.execute("""
                UPDATE users SET role = 'workspace_user'
                WHERE role IN ('workspace_analyst', 'workspace_viewer')
            """)
            print("[OK] Migrated legacy users to workspace_user")
        else:
            print("[OK] No users with legacy roles found")
        
        # Note: PostgreSQL doesn't support removing enum values directly
        # We would need to recreate the enum, but since we're keeping them
        # in the model for now (custom='custom'), we'll skip this step
        
        print("\n" + "=" * 60)
        print("[SUCCESS] Legacy role cleanup complete!")
        print("=" * 60)
        print("\nNote: Enum values kept for backwards compatibility")
        print("Users migrated to workspace_user can have custom_role_id")
        print("=" * 60)
        
    finally:
        await conn.close()

if __name__ == "__main__":
    asyncio.run(migrate())
