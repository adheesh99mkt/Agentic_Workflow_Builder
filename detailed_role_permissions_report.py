import asyncio
import uuid
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy import select
from models import (
    User, Workspace, WorkspaceRole, MasterRole, 
    RoleMenuItemMapping, MenuItem, MenuCategory
)
from config import settings

async def generate_detailed_role_permissions_report():
    """Generate a detailed report of all role permissions"""
    engine = create_async_engine(settings.database_url.replace('postgresql://', 'postgresql+asyncpg://'))
    
    async with AsyncSession(engine) as session:
        try:
            print("=" * 100)
            print("🔐 DETAILED ROLE-BASED MENU ACCESS PERMISSIONS REPORT")
            print("=" * 100)
            
            # Get all master roles ordered by hierarchy
            master_roles_result = await session.execute(
                select(MasterRole).order_by(MasterRole.hierarchy_level)
            )
            master_roles = master_roles_result.scalars().all()
            
            # Get all menu categories
            categories_result = await session.execute(
                select(MenuCategory).order_by(MenuCategory.sort_order)
            )
            categories = categories_result.scalars().all()
            
            # Get all menu items with their categories
            menu_items_result = await session.execute(
                select(MenuItem)
                .join(MenuCategory, MenuItem.category_id == MenuCategory.id)
                .order_by(MenuCategory.sort_order, MenuItem.sort_order)
            )
            menu_items_with_categories = menu_items_result.all()
            
            print(f"\n📊 TOTAL SYSTEM RESOURCES:")
            print(f"  • Master Roles: {len(master_roles)}")
            print(f"  • Menu Categories: {len(categories)}")
            print(f"  • Menu Items: {len(menu_items_with_categories)}")
            
            # Detailed permissions by role
            print(f"\n" + "=" * 100)
            print("📋 DETAILED PERMISSIONS BY ROLE")
            print("=" * 100)
            
            role_permissions = {}
            
            for master_role in master_roles:
                print(f"\n👑 {master_role.display_name.upper()} (Level {master_role.hierarchy_level})")
                print("-" * 60)
                
                # Get workspace role for this master role
                ws_role_result = await session.execute(
                    select(WorkspaceRole)
                    .where(WorkspaceRole.master_role_id == master_role.id)
                )
                workspace_role = ws_role_result.scalars().first()
                
                if not workspace_role:
                    print("  ❌ No workspace role found")
                    continue
                
                # Get accessible menu items
                accessible_items_result = await session.execute(
                    select(MenuItem, MenuCategory)
                    .join(MenuCategory, MenuItem.category_id == MenuCategory.id)
                    .join(RoleMenuItemMapping)
                    .where(RoleMenuItemMapping.workspace_role_id == workspace_role.id)
                    .where(RoleMenuItemMapping.is_visible == True)
                    .order_by(MenuCategory.sort_order, MenuItem.sort_order)
                )
                accessible_items = accessible_items_result.all()
                
                # Store for summary
                role_permissions[master_role.name] = {
                    'display_name': master_role.display_name,
                    'items': [item[0].name for item in accessible_items],
                    'count': len(accessible_items)
                }
                
                print(f"  📊 Total Accessible Items: {len(accessible_items)}")
                
                # Group by category
                category_items = {}
                for item, category in accessible_items:
                    if category.name not in category_items:
                        category_items[category.name] = []
                    category_items[category.name].append(item)
                
                # Display by category
                for category_name in ['home', 'studio', 'developer', 'administration', 'settings']:
                    if category_name in category_items:
                        items = category_items[category_name]
                        category_display = category_name.upper()
                        print(f"\n  📁 {category_display} ({len(items)} items):")
                        for item in items:
                            print(f"    • {item.display_name} ({item.name})")
            
            # Verification Summary
            print(f"\n" + "=" * 100)
            print("✅ PERMISSIONS VERIFICATION SUMMARY")
            print("=" * 100)
            
            # Key permissions verification
            key_permissions = {
                'Roles Tab Access': 'view_roles',
                'Consumers Tab Access': 'view_consumers',
                'Workspaces Tab Access': 'view_workspaces',
                'Users Tab Access': 'view_users',
                'Theme Access': 'manage_theme',
                'Developer Menu Access': 'view_developer'
            }
            
            print(f"\n🔐 KEY PERMISSIONS VERIFICATION:")
            print("-" * 50)
            
            for permission_name, permission_key in key_permissions.items():
                print(f"\n  {permission_name}:")
                for role_name, role_data in role_permissions.items():
                    has_access = '✅ YES' if permission_key in role_data['items'] else '❌ NO'
                    print(f"    {role_data['display_name']:<20}: {has_access}")
            
            # Access Level Summary
            print(f"\n" + "=" * 100)
            print("📈 ACCESS LEVEL SUMMARY")
            print("=" * 100)
            
            print(f"\n📊 MENU ITEMS ACCESSIBLE BY ROLE:")
            print("-" * 50)
            for role_name, role_data in role_permissions.items():
                print(f"  {role_data['display_name']:<20}: {role_data['count']} items")
            
            # Permission Matrix
            print(f"\n📋 PERMISSION MATRIX:")
            print("-" * 80)
            
            # Header
            role_names = [role_data['display_name'] for role_data in role_permissions.values()]
            header = f"{'PERMISSION':<25} " + " ".join([f"{name:<15}" for name in role_names])
            print(header)
            print("-" * len(header))
            
            # Check each menu item
            all_menu_items = [item[0] for item in menu_items_with_categories]
            for item in all_menu_items:
                access_row = [item.display_name]
                for role_name, role_data in role_permissions.items():
                    has_access = '✅' if item.name in role_data['items'] else '❌'
                    access_row.append(has_access)
                row_format = f"{access_row[0]:<25} " + " ".join([f"{status:<15}" for status in access_row[1:]])
                print(row_format)
            
            await engine.dispose()
            
        except Exception as e:
            print(f'❌ Failed to generate report: {e}')
            raise

if __name__ == '__main__':
    asyncio.run(generate_detailed_role_permissions_report())