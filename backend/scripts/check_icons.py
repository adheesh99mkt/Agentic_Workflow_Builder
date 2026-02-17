"""
Check menu items with their icons and display names.
"""

import asyncio
from sqlalchemy import select
from database import AsyncSessionLocal
from models import MasterPermissionMenu

async def check_icons():
    """Check menu items with their icons and display names"""
    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(MasterPermissionMenu)
            .where(MasterPermissionMenu.is_menu_item == True)
            .order_by(MasterPermissionMenu.sort_order)
        )
        items = result.scalars().all()
        
        print('Menu items with icons and display names:')
        for item in items:
            print(f'- {item.name} -> icon: {item.icon}, display_name: {item.display_name}')

if __name__ == "__main__":
    asyncio.run(check_icons())