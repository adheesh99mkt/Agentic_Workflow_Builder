import asyncio
import uuid
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy import select
from models import User, Workspace, WorkspaceRole, MasterRole, RoleMenuItemMapping, MenuItem
from config import settings

async def create_test_users():
    """Create test users for each role type"""
    engine = create_async_engine(settings.database_url.replace('postgresql://', 'postgresql+asyncpg://'))
    
    async with AsyncSession(engine) as session:
        try:
            # Get the platform workspace
            workspace_result = await session.execute(
                select(Workspace).where(Workspace.name == 'Platform')
            )
            workspace = workspace_result.scalars().first()
            
            if not workspace:
                print('Platform workspace not found!')
                return
            
            # Get all master roles
            master_roles_result = await session.execute(select(MasterRole))
            master_roles = master_roles_result.scalars().all()
            
            # Create test users for each role
            for master_role in master_roles:
                # Get workspace role for this master role
                ws_role_result = await session.execute(
                    select(WorkspaceRole)
                    .where(WorkspaceRole.workspace_id == workspace.id)
                    .where(WorkspaceRole.master_role_id == master_role.id)
                )
                workspace_role = ws_role_result.scalars().first()
                
                if not workspace_role:
                    print(f'Workspace role not found for {master_role.display_name}!')
                    continue
                
                # Create test user
                user_email = f'test_{master_role.name}@platform.com'
                
                # Check if user already exists
                existing_user_result = await session.execute(
                    select(User).where(User.email == user_email)
                )
                existing_user = existing_user_result.scalars().first()
                
                if existing_user:
                    print(f'User {user_email} already exists')
                    continue
                
                user = User(
                    id=uuid.uuid4(),
                    keycloak_id=uuid.uuid4(),
                    email=user_email,
                    name=f'Test {master_role.display_name}',
                    workspace_id=workspace.id,
                    workspace_role_id=workspace_role.id,
                    is_active=True
                )
                
                session.add(user)
                print(f'✅ Created test user: {user_email} ({master_role.display_name})')
            
            await session.commit()
            await engine.dispose()
            
        except Exception as e:
            await session.rollback()
            print(f'❌ Failed to create test users: {e}')
            raise

async def test_all_role_access():
    """Test menu access for all role types"""
    engine = create_async_engine(settings.database_url.replace('postgresql://', 'postgresql+asyncpg://'))
    
    async with AsyncSession(engine) as session:
        try:
            print("🔍 Testing Role-Based Menu Access Control")
            print("=" * 60)
            
            # Get all master roles
            master_roles_result = await session.execute(select(MasterRole))
            master_roles = master_roles_result.scalars().all()
            
            # Test each role
            for master_role in master_roles:
                print(f"\n📋 {master_role.display_name.upper()} ROLE ACCESS:")
                print("-" * 40)
                
                # Get test user for this role
                user_email = f'test_{master_role.name}@platform.com'
                user_result = await session.execute(
                    select(User).where(User.email == user_email)
                )
                user = user_result.scalars().first()
                
                if not user:
                    print(f"  ❌ No test user found for {master_role.display_name}")
                    continue
                
                # Get user's workspace role
                ws_role_result = await session.execute(
                    select(WorkspaceRole).where(WorkspaceRole.id == user.workspace_role_id)
                )
                workspace_role = ws_role_result.scalars().first()
                
                # Get accessible menu items
                menu_items_result = await session.execute(
                    select(MenuItem)
                    .join(RoleMenuItemMapping)
                    .where(RoleMenuItemMapping.workspace_role_id == workspace_role.id)
                    .where(RoleMenuItemMapping.is_visible == True)
                    .order_by(MenuItem.name)
                )
                menu_items = menu_items_result.scalars().all()
                
                print(f"  👤 User: {user.email}")
                print(f"  🔑 Role: {master_role.display_name}")
                print(f"  📊 Accessible Menu Items ({len(menu_items)}):")
                
                # Group by category for better readability
                categories = {}
                for item in menu_items:
                    # Get category name
                    category_result = await session.execute(
                        select(MenuItem.category)
                        .where(MenuItem.id == item.category_id)
                    )
                    category = category_result.scalars().first()
                    category_name = category.name if category else 'Unknown'
                    
                    if category_name not in categories:
                        categories[category_name] = []
                    categories[category_name].append(item)
                
                # Display by category
                for category_name, items in categories.items():
                    print(f"    📁 {category_name.upper()}:")
                    for item in items:
                        print(f"      • {item.display_name} ({item.name})")
                
                # Check specific key permissions
                item_names = [item.name for item in menu_items]
                print(f"\n  🔐 Key Permissions Check:")
                key_permissions = [
                    ('Roles tab', 'view_roles'),
                    ('Consumers tab', 'view_consumers'), 
                    ('Workspaces tab', 'view_workspaces'),
                    ('Users tab', 'view_users'),
                    ('Theme access', 'manage_theme'),
                    ('Developer menu', 'view_db_config')  # Check if they have access to any developer item
                ]
                
                for permission_name, permission_key in key_permissions:
                    status = '✅ YES' if permission_key in item_names else '❌ NO'
                    print(f"    {permission_name}: {status}")
            
            await engine.dispose()
            
        except Exception as e:
            print(f'❌ Failed to test role access: {e}')
            raise

async def generate_role_permissions_summary():
    """Generate a comprehensive summary of all role permissions"""
    engine = create_async_engine(settings.database_url.replace('postgresql://', 'postgresql+asyncpg://'))
    
    async with AsyncSession(engine) as session:
        try:
            print("\n" + "=" * 80)
            print("📊 COMPREHENSIVE ROLE-BASED MENU ACCESS PERMISSIONS SUMMARY")
            print("=" * 80)
            
            # Get all master roles ordered by hierarchy
            master_roles_result = await session.execute(
                select(MasterRole).order_by(MasterRole.hierarchy_level)
            )
            master_roles = master_roles_result.scalars().all()
            
            # Get all menu items
            menu_items_result = await session.execute(
                select(MenuItem).order_by(MenuItem.category_id, MenuItem.sort_order)
            )
            all_menu_items = menu_items_result.scalars().all()
            
            # Create category mapping
            categories = {}
            for item in all_menu_items:
                category_result = await session.execute(
                    select(MenuItem.category).where(MenuItem.id == item.category_id)
                )
                category = category_result.scalars().first()
                if category:
                    if category.name not in categories:
                        categories[category.name] = []
                    categories[category.name].append(item)
            
            # Generate summary table
            print("\n📋 MENU ACCESS PERMISSIONS BY ROLE:")
            print("-" * 80)
            
            # Header
            role_names = [role.display_name for role in master_roles]
            header = f"{'MENU ITEM':<25} {'CATEGORY':<15} " + " ".join([f"{name:<12}" for name in role_names])
            print(header)
            print("-" * len(header))
            
            # Menu items by category
            for category_name, items in categories.items():
                print(f"\n📁 {category_name.upper()}:")
                print("-" * 40)
                
                for item in items:
                    # Check access for each role
                    access_status = []
                    for master_role in master_roles:
                        # Get workspace role
                        ws_role_result = await session.execute(
                            select(WorkspaceRole)
                            .where(WorkspaceRole.master_role_id == master_role.id)
                        )
                        workspace_role = ws_role_result.scalars().first()
                        
                        if workspace_role:
                            # Check if role has access to this menu item
                            mapping_result = await session.execute(
                                select(RoleMenuItemMapping)
                                .where(RoleMenuItemMapping.workspace_role_id == workspace_role.id)
                                .where(RoleMenuItemMapping.menu_item_id == item.id)
                                .where(RoleMenuItemMapping.is_visible == True)
                            )
                            mapping = mapping_result.scalars().first()
                            status = "✅" if mapping else "❌"
                        else:
                            status = "❌"
                        
                        access_status.append(status)
                    
                    # Display item with access status
                    item_display = f"{item.display_name} ({item.name})"
                    print(f"  {item_display:<35} {' '.join(access_status)}")
            
            # Summary statistics
            print("\n" + "=" * 80)
            print("📈 ACCESS SUMMARY BY ROLE:")
            print("=" * 80)
            
            for master_role in master_roles:
                # Get workspace role
                ws_role_result = await session.execute(
                    select(WorkspaceRole)
                    .where(WorkspaceRole.master_role_id == master_role.id)
                )
                workspace_role = ws_role_result.scalars().first()
                
                if workspace_role:
                    # Count accessible items
                    accessible_items_result = await session.execute(
                        select(MenuItem)
                        .join(RoleMenuItemMapping)
                        .where(RoleMenuItemMapping.workspace_role_id == workspace_role.id)
                        .where(RoleMenuItemMapping.is_visible == True)
                    )
                    accessible_items = accessible_items_result.scalars().all()
                    
                    print(f"  {master_role.display_name:<20}: {len(accessible_items)} menu items accessible")
                else:
                    print(f"  {master_role.display_name:<20}: No workspace role found")
            
            await engine.dispose()
            
        except Exception as e:
            print(f'❌ Failed to generate summary: {e}')
            raise

if __name__ == '__main__':
    # First create test users
    print("🔧 Creating test users for all roles...")
    asyncio.run(create_test_users())
    
    # Test access for all roles
    print("\n🔍 Testing role-based access control...")
    asyncio.run(test_all_role_access())
    
    # Generate comprehensive summary
    print("\n📊 Generating permissions summary...")
    asyncio.run(generate_role_permissions_summary())
    
    print("\n" + "=" * 80)
    print("🎉 Role-based access control verification complete!")
    print("=" * 80)