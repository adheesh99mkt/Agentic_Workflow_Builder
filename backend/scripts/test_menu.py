"""
Test script to verify the new menu structure is working correctly.
"""

import asyncio
from sqlalchemy import select
from database import AsyncSessionLocal
from models import MasterPermissionMenu, WorkspaceRole, RolePermissionMenuMapping

async def test_menu_structure():
    """Test the new menu structure"""
    async with AsyncSessionLocal() as session:
        # Get all menu items
        result = await session.execute(
            select(MasterPermissionMenu)
            .where(MasterPermissionMenu.is_menu_item == True)
            .order_by(MasterPermissionMenu.sort_order)
        )
        items = result.scalars().all()
        
        print(f"Found {len(items)} menu items:")
        for item in items:
            print(f"- {item.name} ({item.menu_category}) -> {item.url_pattern}")
        
        # Test role permissions for consumer_admin
        print("\nTesting consumer_admin permissions:")
        consumer_admin_role = await session.execute(
            select(WorkspaceRole)
            .join(WorkspaceRole.master_role)
            .where(WorkspaceRole.is_system_role == True)
            .where(WorkspaceRole.master_role.has(name="consumer_admin"))
        )
        consumer_admin = consumer_admin_role.scalar()
        
        if consumer_admin:
            result = await session.execute(
                select(MasterPermissionMenu)
                .join(RolePermissionMenuMapping)
                .where(RolePermissionMenuMapping.workspace_role_id == consumer_admin.id)
                .where(MasterPermissionMenu.is_menu_item == True)
                .order_by(MasterPermissionMenu.sort_order)
            )
            consumer_permissions = result.scalars().all()
            
            print(f"Consumer admin has {len(consumer_permissions)} menu items:")
            for item in consumer_permissions:
                print(f"- {item.name} ({item.menu_category}) -> {item.url_pattern}")

if __name__ == "__main__":
    asyncio.run(test_menu_structure())