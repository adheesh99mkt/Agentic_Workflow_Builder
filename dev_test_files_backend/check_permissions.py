"""
Check what permissions exist in master_permission_menu table
"""
import asyncio
from sqlalchemy import select
from database import get_db
from models import MasterPermissionMenu


async def check_permissions():
    """List all available permissions"""
    async for db in get_db():
        print("\n=== MASTER PERMISSIONS ===\n")

        stmt = select(MasterPermissionMenu).order_by(MasterPermissionMenu.sort_order)
        result = await db.execute(stmt)
        permissions = result.scalars().all()

        print(f"Total permissions: {len(permissions)}\n")

        for perm in permissions:
            print(f"Name: {perm.name}")
            print(f"  Display: {perm.display_name}")
            print(f"  ID: {perm.id}")
            print(f"  URL: {perm.url_pattern}")
            print(f"  Is Menu: {perm.is_menu_item}")
            print(f"  Icon: {perm.icon}")
            print()

        break


if __name__ == "__main__":
    asyncio.run(check_permissions())
