import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy import select
from models import WorkspaceRole, MasterRole, MenuItem, MenuCategory, RoleMenuItemMapping
from config import settings

async def test_hierarchical_access_control():
    engine = create_async_engine(settings.database_url.replace('postgresql://', 'postgresql+asyncpg://'))
    
    async with AsyncSession(engine) as session:
        print("=== HIERARCHICAL ACCESS CONTROL TEST ===\n")
        
        # Get all master roles
        master_roles_result = await session.execute(select(MasterRole))
        master_roles = master_roles_result.scalars().all()
        
        # Get all menu categories
        categories_result = await session.execute(select(MenuCategory))
        categories = categories_result.scalars().all()
        
        print("Testing hierarchical access control logic:")
        print("1. If a category has NO accessible items, it should not be visible")
        print("2. If a category has accessible items, it should be visible")
        print("3. Parent category access depends on child item access\n")
        
        for master_role in master_roles:
            print(f"--- {master_role.display_name.upper()} ROLE ---")
            
            # Get workspace role for this master role
            ws_role_result = await session.execute(
                select(WorkspaceRole)
                .where(WorkspaceRole.master_role_id == master_role.id)
            )
            workspace_role = ws_role_result.scalars().first()
            
            if not workspace_role:
                print(f"  No workspace role found!")
                continue
            
            # Get all accessible menu items for this role
            items_result = await session.execute(
                select(MenuItem)
                .join(RoleMenuItemMapping)
                .where(RoleMenuItemMapping.workspace_role_id == workspace_role.id)
                .where(RoleMenuItemMapping.is_visible == True)
            )
            accessible_items = items_result.scalars().all()
            
            print(f"  Accessible menu items: {len(accessible_items)}")
            
            # Group by category
            category_access = {}
            for item in accessible_items:
                if item.category_id not in category_access:
                    category_access[item.category_id] = []
                category_access[item.category_id].append(item)
            
            # Check each category
            for category in categories:
                accessible_in_category = category_access.get(category.id, [])
                has_access = len(accessible_in_category) > 0
                status = "✅ VISIBLE" if has_access else "❌ HIDDEN"
                
                print(f"  Category '{category.display_name}': {status} ({len(accessible_in_category)} items)")
                
                if has_access:
                    for item in accessible_in_category:
                        print(f"    - {item.display_name}")
                else:
                    # Verify no items are mapped to this role in this category
                    all_category_items_result = await session.execute(
                        select(MenuItem)
                        .where(MenuItem.category_id == category.id)
                    )
                    all_category_items = all_category_items_result.scalars().all()
                    
                    # Check if any of these items are mapped to the role
                    for item in all_category_items:
                        mapping_result = await session.execute(
                            select(RoleMenuItemMapping)
                            .where(RoleMenuItemMapping.workspace_role_id == workspace_role.id)
                            .where(RoleMenuItemMapping.menu_item_id == item.id)
                            .where(RoleMenuItemMapping.is_visible == True)
                        )
                        mapping = mapping_result.scalars().first()
                        if mapping:
                            print(f"    WARNING: Item '{item.display_name}' exists but not in accessible list!")
            
            print()
        
        await engine.dispose()

if __name__ == "__main__":
    asyncio.run(test_hierarchical_access_control())