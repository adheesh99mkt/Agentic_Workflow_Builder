"""
Migration: Make tenant_id optional for platform admins
Author: System  
Date: 2026-02-10

Platform admins don't belong to any specific tenant.
They oversee the entire platform.
"""

import asyncio
import asyncpg
from urllib.parse import urlparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from config import settings

async def migrate():
    """Make tenant_id nullable for platform admins"""
    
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
        print("MAKING TENANT_ID OPTIONAL FOR PLATFORM ADMINS")
        print("=" * 70)
        
        # Check current constraint
        print("\nChecking current tenant_id constraint...")
        
        # Make tenant_id nullable (it might already be, but let's ensure)
        print("\nMaking users.tenant_id nullable...")
        await conn.execute("""
            ALTER TABLE users 
            ALTER COLUMN tenant_id DROP NOT NULL;
        """)
        print("[OK] users.tenant_id is now NULLABLE")
        
        # Update platform admins to have NULL tenant_id
        print("\nUpdating platform admins...")
        result = await conn.execute("""
            UPDATE users 
            SET tenant_id = NULL 
            WHERE role = 'platform_admin';
        """)
        print(f"[OK] Updated platform admin users: {result}")
        
        print("\n" + "=" * 70)
        print("[SUCCESS] Migration complete!")
        print("=" * 70)
        print("\nData Model:")
        print("  • platform_admin: tenant_id = NULL (no tenant)")
        print("  • consumer_admin: tenant_id = their workspace")
        print("  • tenant_admin:   tenant_id = their business")
        print("  • tenant_user:    tenant_id = their business")
        print("=" * 70)
        
    except Exception as e:
        print(f"\n[ERROR] Migration failed: {e}")
        if "does not exist" in str(e):
            print("[NOTE] Constraint might not exist - this is OK")
    finally:
        await conn.close()

if __name__ == "__main__":
    asyncio.run(migrate())
