"""
Comprehensive Setup Script for AI Platform
Handles all initial seeding and configuration for:
- Master Roles and Permissions
- Menu System with Role Access Control
- Default Master Table Values
- Workspace Configuration
- Theme and Layout Defaults
- Builder System Initialization
"""

import asyncio
import logging
import uuid
from typing import Dict, List
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from config import settings
from models import (
    # Core models
    Workspace, WorkspaceStatus, WorkspaceRole,
    MasterRole, MasterPermissionMenu, RolePermissionMenuMapping,
    User, DBType,
    # Menu system
    MenuCategory, MenuItem, RoleMenuItemMapping,
    # Theme system  
    MasterThemeVariant, MasterLayoutVariant,
    ColorThemeBundleType, LayoutVariants,
    # Builder system
    Builder, BuilderType,
)
from models.menu import WorkspaceMenuConfig
from services.encryption import encrypt_credentials

logger = logging.getLogger(__name__)

# Fixed UUIDs for consistency
PLATFORM_WORKSPACE_ID = uuid.UUID("00000000-0000-0000-0000-000000000000")
SYSTEM_ROLE_IDS = {
    "platform_admin": uuid.UUID("00000000-0000-0000-0000-000000000001"),
    "consumer_admin": uuid.UUID("00000000-0000-0000-0000-000000000002"), 
    "workspace_admin": uuid.UUID("00000000-0000-0000-0000-000000000003"),
    "workspace_user": uuid.UUID("00000000-0000-0000-0000-000000000004"),
}

# Master Permission Menu Data
PERMISSIONS_DATA = [
    # Home Section
    ("view_dashboard", "Dashboard", "View dashboard", "home", "/api/v1/dashboard", "GET", True, "LayoutDashboard", 1, "dashboard.read", "dashboard", "read"),
    
    # Studio Section
    ("view_studio", "Studio", "View studio", "studio", "/api/v1/studio", "GET", True, "BotIcon", 2, "studio.read", "studio", "read"),
    ("view_agents", "Agents", "View AI agents", "studio", "/api/v1/studio/agents", "GET", True, "BotIcon", 3, "agent.read", "agent", "read"),
    ("create_agent", "Create Agent", "Create new AI agent", "studio", "/api/v1/studio/agents", "POST", False, None, 4, "agent.create", "agent", "create"),
    ("update_agent", "Update Agent", "Update existing AI agent", "studio", "/api/v1/studio/agents/*", "PUT", False, None, 5, "agent.update", "agent", "update"),
    ("delete_agent", "Delete Agent", "Delete AI agent", "studio", "/api/v1/studio/agents/*", "DELETE", False, None, 6, "agent.delete", "agent", "delete"),
    ("execute_agent", "Execute Agent", "Execute/run AI agent", "studio", "/api/v1/studio/agents/*/execute", "POST", False, None, 7, "agent.execute", "agent", "execute"),
    ("view_templates", "Templates", "View agent templates", "studio", "/api/v1/studio/templates", "GET", True, "TemplateIcon", 8, "template.read", "template", "read"),
    ("manage_templates", "Manage Templates", "Create, update, delete templates", "studio", "/api/v1/studio/templates/*", "ALL", False, None, 9, "template.manage", "template", "manage"),
    ("clone_template", "Clone Template", "Clone template to create agent", "studio", "/api/v1/studio/templates/*/clone", "POST", False, None, 10, "template.clone", "template", "clone"),
    
    # Developer Section
    ("view_developer", "Developer", "View developer tools", "developer", "/api/v1/developer", "GET", True, "Server", 11, "developer.read", "developer", "read"),
    ("view_db_config", "DB Config", "View database configuration", "developer", "/api/v1/developer/db_config", "GET", True, "Database", 12, "db_config.read", "db_config", "read"),
    ("manage_db_config", "Manage DB Config", "Create, update, delete database config", "developer", "/api/v1/developer/db_config/*", "ALL", False, None, 13, "db_config.manage", "db_config", "manage"),
    ("view_db_schema", "DB Schema", "View database schema", "developer", "/api/v1/developer/db_schema", "GET", True, "Database", 14, "db_schema.read", "db_schema", "read"),
    ("analyze_schema", "Analyze Schema", "Analyze and introspect schema", "developer", "/api/v1/developer/db_schema/analyze", "POST", False, None, 15, "db_schema.analyze", "db_schema", "analyze"),
    ("view_api_key", "API Key", "View API keys", "developer", "/api/v1/developer/api_key", "GET", True, "Key", 16, "api_key.read", "api_key", "read"),
    ("manage_api_key", "Manage API Key", "Create, update, delete API keys", "developer", "/api/v1/developer/api_key/*", "ALL", False, None, 17, "api_key.manage", "api_key", "manage"),
    
    # Administration Section
    ("view_administration", "Administration", "View administration", "administration", "/api/v1/administration", "GET", True, "Building2", 18, "administration.read", "administration", "read"),
    ("view_consumers", "Consumers", "View list of all consumers", "administration", "/api/v1/administration/consumers", "GET", True, "UsersIcon", 19, "consumer.read", "consumer", "read"),
    ("manage_consumers", "Manage Consumers", "Create, update, delete consumers", "administration", "/api/v1/administration/consumers/*", "ALL", False, None, 20, "consumer.manage", "consumer", "manage"),
    ("view_workspaces", "Workspaces", "View list of workspaces", "administration", "/api/v1/administration/workspaces", "GET", True, "BuildingIcon", 21, "workspace.read", "workspace", "read"),
    ("manage_workspaces", "Manage Workspaces", "Create, update, delete workspaces", "administration", "/api/v1/administration/workspaces/*", "ALL", False, None, 22, "workspace.manage", "workspace", "manage"),
    ("view_users", "Users", "View users", "administration", "/api/v1/administration/users", "GET", True, "UserIcon", 23, "user.read", "user", "read"),
    ("manage_users", "Manage Users", "Invite, update, remove users", "administration", "/api/v1/administration/users/*", "ALL", False, None, 24, "user.manage", "user", "manage"),
    ("manage_user_permissions", "Manage User Permissions", "Assign custom permissions", "administration", "/api/v1/administration/users/*/permissions", "PUT", False, None, 25, "user.assign_permission", "user", "assign_permission"),
    ("invite_consumer", "Invite Consumer", "Invite new consumer admin", "administration", "/api/v1/administration/invitations/consumer", "POST", False, None, 26, "consumer.invite", "consumer", "invite"),
    ("invite_workspace_admin", "Invite Workspace Admin", "Invite new workspace admin", "administration", "/api/v1/administration/invitations/workspace", "POST", False, None, 27, "workspace.invite_admin", "workspace", "invite_admin"),
    ("invite_workspace_user", "Invite Workspace User", "Invite new workspace user", "administration", "/api/v1/administration/invitations/user", "POST", False, None, 28, "user.invite", "user", "invite"),
    
    # Profile Section
    ("view_profile", "View Profile", "View personal profile", "profile", "/api/v1/profile/view", "GET", True, "UserIcon", 29, "profile.read", "profile", "read"),
    ("manage_theme", "Theme", "Manage theme and layout settings", "profile", "/api/v1/profile/theme", "GET", True, "Palette", 30, "theme.manage", "theme", "manage"),
]

# Role-specific permissions
ROLE_PERMISSIONS = {
    "platform_admin": [p[0] for p in PERMISSIONS_DATA],  # All permissions
    "consumer_admin": [
        "view_dashboard", "view_studio", "view_agents", "create_agent", "update_agent", "delete_agent", "execute_agent",
        "view_templates", "manage_templates", "clone_template", "view_developer", "view_db_config", "manage_db_config", 
        "view_db_schema", "analyze_schema", "view_api_key", "manage_api_key",
        "view_administration", "view_workspaces", "manage_workspaces", "view_users", "manage_users",
        "manage_user_permissions", "invite_workspace_admin", "invite_workspace_user", "view_profile", "manage_theme"
    ],
    "workspace_admin": [
        "view_dashboard", "view_studio", "view_agents", "create_agent", "update_agent", "delete_agent", "execute_agent",
        "view_templates", "manage_templates", "clone_template", "view_developer", "view_db_config", "manage_db_config", 
        "view_db_schema", "analyze_schema", "view_api_key", "manage_api_key",
        "view_administration", "view_workspaces", "manage_workspaces", "view_users", "manage_users",
        "manage_user_permissions", "invite_workspace_user", "view_profile", "manage_theme"
    ],
    "workspace_user": [
        "view_dashboard", "view_studio", "view_agents", "execute_agent", "view_templates", "clone_template",
        "view_developer", "view_db_config", "view_db_schema", "view_api_key", "view_profile"
    ],
}

# Menu Categories
MENU_CATEGORIES = [
    ("home", "Home", "LayoutDashboard", 1),
    ("studio", "Studio", "BotIcon", 2),
    ("developer", "Developer", "Server", 3),
    ("administration", "Administration", "Building2", 4),
    ("profile", "Profile", "UserIcon", 5),
]

# Menu Items (matching PERMISSIONS_DATA but focused on menu items)
MENU_ITEMS = [
    # Home
    ("home", "view_dashboard", "Dashboard", "/api/v1/dashboard", "/dashboard", "LayoutDashboard", 1),
    # Studio
    ("studio", "view_studio", "Studio", "/api/v1/studio", "/studio", "BotIcon", 1),
    ("studio", "view_agents", "Agents", "/api/v1/studio/agents", "/studio/agents", "BotIcon", 2),
    ("studio", "view_templates", "Templates", "/api/v1/studio/templates", "/studio/templates", "TemplateIcon", 3),
    # Developer
    ("developer", "view_developer", "Developer", "/api/v1/developer", "/developer", "Server", 1),
    ("developer", "view_db_config", "DB Config", "/api/v1/developer/db_config", "/developer/db_config", "Database", 2),
    ("developer", "view_db_schema", "DB Schema", "/api/v1/developer/db_schema", "/developer/db_schema", "Database", 3),
    ("developer", "view_api_key", "API Key", "/api/v1/developer/api_key", "/developer/api_key", "Key", 4),
    # Administration
    ("administration", "view_administration", "Administration", "/api/v1/administration", "/administration", "Building2", 1),
    ("administration", "view_consumers", "Consumers", "/api/v1/administration/consumers", "/administration/consumers", "UsersIcon", 2),
    ("administration", "view_workspaces", "Workspaces", "/api/v1/administration/workspaces", "/administration/workspaces", "BuildingIcon", 3),
    ("administration", "view_users", "Users", "/api/v1/administration/users", "/administration/users", "UserIcon", 4),
    # Profile
    ("profile", "view_profile", "View Profile", "/api/v1/profile/view", "/profile/view", "UserIcon", 1),
    ("profile", "manage_theme", "Theme", "/api/v1/profile/theme", "/profile/theme", "Palette", 2),
]

# Theme Variants
THEME_VARIANTS = [
    ("light", "Light", "Default light theme", ColorThemeBundleType.light),
    ("dark", "Dark", "Dark theme", ColorThemeBundleType.dark),
    ("auto", "Auto", "Follow system preference", ColorThemeBundleType.auto),
    ("high_contrast", "High Contrast", "High contrast for accessibility", ColorThemeBundleType.high_contrast),
    ("nord", "Nord", "Nord color palette", ColorThemeBundleType.nord),
    ("solarized_light", "Solarized Light", "Solarized light theme", ColorThemeBundleType.solarized_light),
    ("solarized_dark", "Solarized Dark", "Solarized dark theme", ColorThemeBundleType.solarized_dark),
    ("dracula", "Dracula", "Dracula theme", ColorThemeBundleType.dracula),
    ("monokai", "Monokai", "Monokai theme", ColorThemeBundleType.monokai),
]

# Layout Variants
LAYOUT_VARIANTS = [
    ("modern", "Modern", "Modern layout", LayoutVariants.modern),
    ("compact", "Compact", "Compact layout", LayoutVariants.compact),
    ("classic", "Classic", "Classic layout", LayoutVariants.classic),
    ("spacious", "Spacious", "Spacious layout", LayoutVariants.spacious),
    ("minimal", "Minimal", "Minimal layout", LayoutVariants.minimal),
    ("data_dense", "Data Dense", "Data dense layout", LayoutVariants.data_dense),
]

# Builders
BUILDERS = [
    (BuilderType.report, "Report Builder", "KPI dashboards, aggregations, trend reports"),
    (BuilderType.analyst, "Analysis Builder", "Pattern detection, risk analysis, anomaly detection"),
    (BuilderType.domain, "Domain Expert Builder", "Industry templates, domain vocabulary"),
]

async def check_if_seeded(session: AsyncSession) -> bool:
    """Check if the database has already been seeded"""
    try:
        result = await session.execute(select(MasterRole).limit(1))
        return result.scalars().first() is not None
    except Exception:
        # If table doesn't exist, we assume it's not seeded
        return False

async def create_master_roles(session: AsyncSession):
    """Create system master roles"""
    logger.info("👤 Creating master roles...")
    
    for role_key, role_id in SYSTEM_ROLE_IDS.items():
        existing = await session.get(MasterRole, role_id)
        if not existing:
            role = MasterRole(
                id=role_id,
                name=role_key,
                display_name=role_key.replace("_", " ").title(),
                keycloak_role_name=role_key,
                is_system_role=True,
                hierarchy_level={
                    "platform_admin": 1,
                    "consumer_admin": 2,
                    "workspace_admin": 3,
                    "workspace_user": 4,
                }[role_key],
            )
            session.add(role)
            logger.info(f"  Created {role.display_name}")

async def create_master_permissions(session: AsyncSession):
    """Create master permission menu items"""
    logger.info("🔐 Creating master permissions...")
    
    for row in PERMISSIONS_DATA:
        name, display_name, desc, category, url_pattern, http_method, is_menu, icon, sort_order = row[:9]
        code, resource, action = row[9:12] if len(row) >= 12 else (None, None, None)
        
        stmt = select(MasterPermissionMenu).where(MasterPermissionMenu.name == name)
        result = await session.execute(stmt)
        if result.scalars().first() is None:
            perm = MasterPermissionMenu(
                name=name,
                display_name=display_name,
                description=desc,
                menu_category=category,
                url_pattern=url_pattern,
                http_method=http_method,
                is_menu_item=is_menu,
                icon=icon,
                sort_order=sort_order,
                code=code,
                resource=resource,
                action=action,
            )
            session.add(perm)
            logger.info(f"  Created permission: {display_name}")

async def create_menu_system(session: AsyncSession):
    """Create menu categories and items"""
    logger.info("📂 Creating menu system...")
    
    # Create menu categories
    category_map = {}
    for name, display_name, icon, sort_order in MENU_CATEGORIES:
        stmt = select(MenuCategory).where(MenuCategory.name == name)
        result = await session.execute(stmt)
        category = result.scalars().first()
        
        if not category:
            category = MenuCategory(
                id=uuid.uuid4(),
                name=name,
                display_name=display_name,
                icon=icon,
                sort_order=sort_order,
                is_system_category=True,
                is_active=True
            )
            session.add(category)
            logger.info(f"  Created menu category: {display_name}")
        
        category_map[name] = category.id
    
    # Create menu items
    for category_name, name, display_name, url_pattern, route, icon, sort_order in MENU_ITEMS:
        stmt = select(MenuItem).where(MenuItem.name == name)
        result = await session.execute(stmt)
        item = result.scalars().first()
        
        if not item:
            item = MenuItem(
                id=uuid.uuid4(),
                category_id=category_map[category_name],
                name=name,
                display_name=display_name,
                url_pattern=url_pattern,
                route=route,
                icon=icon,
                sort_order=sort_order,
                is_menu_item=True,
                is_active=True
            )
            session.add(item)
            logger.info(f"  Created menu item: {display_name}")

async def create_themes_and_layouts(session: AsyncSession):
    """Create master theme and layout variants"""
    logger.info("🎨 Creating themes and layouts...")
    
    # Create theme variants
    for name, display_name, desc, color_type in THEME_VARIANTS:
        stmt = select(MasterThemeVariant).where(MasterThemeVariant.name == name)
        result = await session.execute(stmt)
        if result.scalars().first() is None:
            theme = MasterThemeVariant(
                name=name,
                display_name=display_name,
                description=desc,
                color_theme_bundle_type=color_type,
            )
            session.add(theme)
            logger.info(f"  Created theme: {display_name}")
    
    # Create layout variants
    for name, display_name, desc, layout_type in LAYOUT_VARIANTS:
        stmt = select(MasterLayoutVariant).where(MasterLayoutVariant.name == name)
        result = await session.execute(stmt)
        if result.scalars().first() is None:
            layout = MasterLayoutVariant(
                name=name,
                display_name=display_name,
                description=desc,
                layout_variant=layout_type,
            )
            session.add(layout)
            logger.info(f"  Created layout: {display_name}")

async def create_builders(session: AsyncSession):
    """Create system builders"""
    logger.info("🏗️ Creating builders...")
    
    for builder_type, name, desc in BUILDERS:
        stmt = select(Builder).where(Builder.type == builder_type)
        result = await session.execute(stmt)
        if result.scalars().first() is None:
            builder = Builder(
                name=name,
                type=builder_type,
                version="1.0",
                status="active",
                description=desc,
            )
            session.add(builder)
            logger.info(f"  Created builder: {name}")

async def create_default_workspace(session: AsyncSession):
    """Create the default platform workspace"""
    logger.info("🏢 Creating default workspace...")
    
    existing = await session.get(Workspace, PLATFORM_WORKSPACE_ID)
    if not existing:
        workspace = Workspace(
            id=PLATFORM_WORKSPACE_ID,
            name="Platform",
            slug="platform",
            status=WorkspaceStatus.active,
            plan_type="enterprise",
            db_type=DBType.postgresql,
            db_config={"encrypted": encrypt_credentials({})},
            schema_metadata={"tables": {}},
            schema_version=0
        )
        session.add(workspace)
        logger.info("  Created Platform workspace")

async def create_workspace_roles(session: AsyncSession):
    """Create workspace roles for the default workspace"""
    logger.info("👔 Creating workspace roles...")
    
    for role_key, master_role_id in SYSTEM_ROLE_IDS.items():
        # Check if workspace role already exists
        stmt = (
            select(WorkspaceRole)
            .where(WorkspaceRole.workspace_id == PLATFORM_WORKSPACE_ID)
            .where(WorkspaceRole.master_role_id == master_role_id)
        )
        result = await session.execute(stmt)
        existing = result.scalars().first()
        
        if not existing:
            ws_role = WorkspaceRole(
                id=uuid.uuid4(),
                workspace_id=PLATFORM_WORKSPACE_ID,
                master_role_id=master_role_id,
                is_system_role=True,
            )
            session.add(ws_role)
            logger.info(f"  Created workspace role: {role_key}")

async def create_role_mappings(session: AsyncSession):
    """Create role-permission and role-menu mappings"""
    logger.info("🔗 Creating role mappings...")
    
    # Get all permissions
    perm_result = await session.execute(select(MasterPermissionMenu))
    permissions = {p.name: p.id for p in perm_result.scalars().all()}
    
    # Get all menu items
    menu_result = await session.execute(select(MenuItem))
    menu_items = {m.name: m.id for m in menu_result.scalars().all()}
    
    # Get workspace roles
    ws_role_result = await session.execute(
        select(WorkspaceRole).where(WorkspaceRole.workspace_id == PLATFORM_WORKSPACE_ID)
    )
    workspace_roles = {str(ws.master_role_id): ws.id for ws in ws_role_result.scalars().all()}
    
    # Create role-permission mappings
    logger.info("  Creating role-permission mappings...")
    for role_key, perm_names in ROLE_PERMISSIONS.items():
        master_role_id = str(SYSTEM_ROLE_IDS[role_key])
        if master_role_id in workspace_roles:
            ws_role_id = workspace_roles[master_role_id]
            
            for perm_name in perm_names:
                perm_id = permissions.get(perm_name)
                if perm_id:
                    # Check if mapping exists
                    stmt = (
                        select(RolePermissionMenuMapping)
                        .where(RolePermissionMenuMapping.workspace_role_id == ws_role_id)
                        .where(RolePermissionMenuMapping.permission_id == perm_id)
                    )
                    result = await session.execute(stmt)
                    if result.scalars().first() is None:
                        mapping = RolePermissionMenuMapping(
                            workspace_role_id=ws_role_id,
                            permission_id=perm_id,
                        )
                        session.add(mapping)
    
    # Create role-menu mappings (for menu visibility)
    logger.info("  Creating role-menu mappings...")
    menu_permissions = {
        "platform_admin": [item[1] for item in MENU_ITEMS],  # All menu items
        "consumer_admin": ["view_dashboard", "view_studio", "view_agents", "view_templates", "view_developer", 
                          "view_db_config", "manage_db_config", "view_db_schema", "analyze_schema", "view_api_key", 
                          "manage_api_key", "view_administration", "view_workspaces", "manage_workspaces", 
                          "view_users", "manage_users", "manage_user_permissions", "invite_workspace_admin", 
                          "invite_workspace_user", "view_profile", "manage_theme"],
        "workspace_admin": ["view_dashboard", "view_studio", "view_agents", "view_templates", "view_developer",
                          "view_db_config", "manage_db_config", "view_db_schema", "analyze_schema", "view_api_key", 
                          "manage_api_key", "view_administration", "view_workspaces", "manage_workspaces", 
                          "view_users", "manage_users", "manage_user_permissions", "invite_workspace_user", 
                          "view_profile", "manage_theme"],
        "workspace_user": ["view_dashboard", "view_studio", "view_agents", "view_templates", "view_developer",
                          "view_db_config", "view_db_schema", "view_api_key", "view_profile"],
    }
    
    for role_key, menu_item_names in menu_permissions.items():
        master_role_id = str(SYSTEM_ROLE_IDS[role_key])
        if master_role_id in workspace_roles:
            ws_role_id = workspace_roles[master_role_id]
            
            for item_name in menu_item_names:
                menu_item_id = menu_items.get(item_name)
                if menu_item_id:
                    # Check if mapping exists
                    stmt = (
                        select(RoleMenuItemMapping)
                        .where(RoleMenuItemMapping.workspace_role_id == ws_role_id)
                        .where(RoleMenuItemMapping.menu_item_id == menu_item_id)
                    )
                    result = await session.execute(stmt)
                    if result.scalars().first() is None:
                        mapping = RoleMenuItemMapping(
                            workspace_role_id=ws_role_id,
                            menu_item_id=menu_item_id,
                            is_visible=True,
                            is_enabled=True
                        )
                        session.add(mapping)
    
    logger.info("  Role mappings created successfully")

async def setup_comprehensive_database():
    """Main setup function that creates all necessary data"""
    # Create engine
    engine = create_async_engine(settings.database_url.replace('postgresql://', 'postgresql+asyncpg://'))
    
    async with AsyncSession(engine) as session:
        try:
            logger.info("🚀 Starting comprehensive database setup...")
            
            # Check if already seeded
            if await check_if_seeded(session):
                logger.info("✅ Database already seeded, skipping setup")
                return
            
            # 1. Create master roles
            await create_master_roles(session)
            
            # 2. Create master permissions
            await create_master_permissions(session)
            
            # 3. Create menu system
            await create_menu_system(session)
            
            # 4. Create themes and layouts
            await create_themes_and_layouts(session)
            
            # 5. Create builders
            await create_builders(session)
            
            # 6. Create default workspace
            await create_default_workspace(session)
            
            # 7. Create workspace roles
            await create_workspace_roles(session)
            
            # 8. Create role mappings
            await create_role_mappings(session)
            
            # Commit all changes
            await session.commit()
            logger.info("✅ Comprehensive database setup completed successfully!")
            
        except Exception as e:
            await session.rollback()
            logger.error(f"❌ Setup failed: {e}", exc_info=True)
            raise
        finally:
            await engine.dispose()

def run_setup_sync():
    """Synchronous wrapper for the setup function"""
    asyncio.run(setup_comprehensive_database())

if __name__ == "__main__":
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )
    
    print("🔧 Comprehensive Application Setup")
    print("=" * 50)
    
    # Run setup
    asyncio.run(setup_comprehensive_database())
    
    print("=" * 50)
    print("🎉 Setup complete! All base tables seeded.")
    print("\nSeeded tables:")
    print("  - Master Roles (4 system roles)")
    print("  - Master Permission Menu (31 permissions)")
    print("  - Menu Categories & Items (14 menu items)")
    print("  - Master Themes (9 variants)")
    print("  - Master Layouts (6 variants)")
    print("  - Builders (3 types)")
    print("  - Default Workspace")
    print("  - Workspace Roles")
    print("  - Role-Permission Mappings")
    print("  - Role-Menu Mappings")