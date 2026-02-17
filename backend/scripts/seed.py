"""
Database seed for fresh bootstrap.
Populates required lookup data after create_all.
Idempotent: skips if master_roles already has data.
"""

import logging
import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.database import AsyncSessionLocal
from backend.models import (
    Workspace,
    WorkspaceStatus,
    MasterRole,
    MasterPermissionMenu,
    WorkspaceRole,
    RolePermissionMenuMapping,
    MasterThemeVariant,
    MasterLayoutVariant,
    Builder,
    BuilderType,
    ColorThemeBundleType,
    LayoutVariants,
)

logger = logging.getLogger(__name__)

PLATFORM_WORKSPACE_ID = uuid.UUID("00000000-0000-0000-0000-000000000000")

SYSTEM_ROLE_IDS = {
    "platform_admin": uuid.UUID("00000000-0000-0000-0000-000000000001"),
    "consumer_admin": uuid.UUID("00000000-0000-0000-0000-000000000002"),
    "workspace_admin": uuid.UUID("00000000-0000-0000-0000-000000000003"),
    "workspace_user": uuid.UUID("00000000-0000-0000-0000-000000000004"),
}

# (name, display_name, desc, category, url_pattern, http_method, is_menu, icon, sort_order, code, resource, action)
PERMISSIONS_DATA = [
    # Home Section (Dashboard)
    ("view_dashboard", "Dashboard", "View dashboard", "home", "/api/v1/dashboard", "GET", True, "LayoutDashboard", 1, "dashboard.read", "dashboard", "read"),
    
    # Studio Section (Agents & Templates)
    ("view_studio", "Studio", "View studio", "studio", "/api/v1/studio", "GET", True, "BotIcon", 2, "studio.read", "studio", "read"),
    ("view_agents", "Agents", "View AI agents", "studio", "/api/v1/studio/agents", "GET", True, "BotIcon", 3, "agent.read", "agent", "read"),
    ("create_agent", "Create Agent", "Create new AI agent", "studio", "/api/v1/studio/agents", "POST", False, None, 4, "agent.create", "agent", "create"),
    ("update_agent", "Update Agent", "Update existing AI agent", "studio", "/api/v1/studio/agents/*", "PUT", False, None, 5, "agent.update", "agent", "update"),
    ("delete_agent", "Delete Agent", "Delete AI agent", "studio", "/api/v1/studio/agents/*", "DELETE", False, None, 6, "agent.delete", "agent", "delete"),
    ("execute_agent", "Execute Agent", "Execute/run AI agent", "studio", "/api/v1/studio/agents/*/execute", "POST", False, None, 7, "agent.execute", "agent", "execute"),
    ("view_templates", "Templates", "View agent templates", "studio", "/api/v1/studio/templates", "GET", True, "TemplateIcon", 8, "template.read", "template", "read"),
    ("manage_templates", "Manage Templates", "Create, update, delete templates", "studio", "/api/v1/studio/templates/*", "ALL", False, None, 9, "template.manage", "template", "manage"),
    ("clone_template", "Clone Template", "Clone template to create agent", "studio", "/api/v1/studio/templates/*/clone", "POST", False, None, 10, "template.clone", "template", "clone"),
    
    # Developer Section (DB Config, Schema, API Key)
    ("view_developer", "Developer", "View developer tools", "developer", "/api/v1/developer", "GET", True, "Server", 11, "developer.read", "developer", "read"),
    ("view_db_config", "DB Config", "View database configuration", "developer", "/api/v1/developer/db_config", "GET", True, "Database", 12, "db_config.read", "db_config", "read"),
    ("manage_db_config", "Manage DB Config", "Create, update, delete database config", "developer", "/api/v1/developer/db_config/*", "ALL", False, None, 13, "db_config.manage", "db_config", "manage"),
    ("view_db_schema", "DB Schema", "View database schema", "developer", "/api/v1/developer/db_schema", "GET", True, "Database", 14, "db_schema.read", "db_schema", "read"),
    ("analyze_schema", "Analyze Schema", "Analyze and introspect schema", "developer", "/api/v1/developer/db_schema/analyze", "POST", False, None, 15, "db_schema.analyze", "db_schema", "analyze"),
    ("view_api_key", "API Key", "View API keys", "developer", "/api/v1/developer/api_key", "GET", True, "Key", 16, "api_key.read", "api_key", "read"),
    ("manage_api_key", "Manage API Key", "Create, update, delete API keys", "developer", "/api/v1/developer/api_key/*", "ALL", False, None, 17, "api_key.manage", "api_key", "manage"),
    
    # Administration Section (Consumers, Workspaces)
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
    
    # Settings Section
    ("view_settings", "Settings", "View application settings", "settings", "/api/v1/settings", "GET", True, "Settings", 31, "settings.read", "settings", "read"),
    ("manage_account", "Account Settings", "Manage account settings", "settings", "/api/v1/settings/account", "GET", True, "User", 32, "account.manage", "account", "manage"),
    ("manage_security", "Security Settings", "Manage security settings", "settings", "/api/v1/settings/security", "GET", True, "Shield", 33, "security.manage", "security", "manage"),
    ("manage_notifications", "Notification Settings", "Manage notification settings", "settings", "/api/v1/settings/notifications", "GET", True, "Bell", 34, "notification.manage", "notification", "manage"),
    ("manage_preferences", "Preference Settings", "Manage user preferences", "settings", "/api/v1/settings/preferences", "GET", True, "SlidersHorizontal", 35, "preference.manage", "preference", "manage"),
]

ROLE_PERMISSIONS = {
    "platform_admin": [p[0] for p in PERMISSIONS_DATA],
    "consumer_admin": [
        "view_dashboard",
        "view_studio", "view_agents", "create_agent", "update_agent", "delete_agent", "execute_agent",
        "view_templates", "manage_templates", "clone_template",
        "view_developer", "view_db_config", "manage_db_config", "view_db_schema", "analyze_schema",
        "view_api_key", "manage_api_key",
        "view_administration", "view_workspaces", "manage_workspaces", "view_users", "manage_users",
        "manage_user_permissions", "invite_workspace_admin", "invite_workspace_user",
        "view_profile", "manage_theme",
        "view_settings", "manage_account", "manage_security", "manage_notifications", "manage_preferences",
    ],
    "workspace_admin": [
        "view_dashboard",
        "view_studio", "view_agents", "create_agent", "update_agent", "delete_agent", "execute_agent",
        "view_templates", "manage_templates", "clone_template",
        "view_developer", "view_db_config", "manage_db_config", "view_db_schema", "analyze_schema",
        "view_api_key", "manage_api_key",
        "view_administration", "view_workspaces", "manage_workspaces", "view_users", "manage_users",
        "manage_user_permissions", "invite_workspace_user",
        "view_profile", "manage_theme",
        "view_settings", "manage_account", "manage_security", "manage_notifications", "manage_preferences",
    ],
    "workspace_user": [
        "view_dashboard",
        "view_studio", "view_agents", "execute_agent",
        "view_templates", "clone_template",
        "view_developer", "view_db_config", "view_db_schema",
        "view_api_key",
        "view_profile",
        "view_settings", "manage_account", "manage_security", "manage_notifications", "manage_preferences",
    ],
}


async def _is_seeded(session: AsyncSession) -> bool:
    """Check if master_roles already has data."""
    result = await session.execute(select(MasterRole).limit(1))
    return result.scalars().first() is not None


async def seed_db() -> None:
    """
    Seed required lookup data. Idempotent.
    Call after init_db() on app startup.
    """
    async with AsyncSessionLocal() as session:
        try:
            # Check if tables exist by trying to query master_roles
            try:
                if await _is_seeded(session):
                    logger.info("Database already seeded, skipping")
                    return
            except Exception as e:
                # If table doesn't exist, continue with seeding
                logger.info(f"Tables not found, proceeding with seeding: {e}")

            logger.info("Seeding database...")

            # 1. Platform workspace
            existing = await session.get(Workspace, PLATFORM_WORKSPACE_ID)
            if not existing:
                platform = Workspace(
                    id=PLATFORM_WORKSPACE_ID,
                    name="Platform",
                    slug="platform",
                    status=WorkspaceStatus.active,
                    plan_type="enterprise",
                )
                session.add(platform)
                await session.flush()
                logger.info("Created Platform workspace")

            # 2. Master roles
            for role_key, role_id in SYSTEM_ROLE_IDS.items():
                existing_role = await session.get(MasterRole, role_id)
                if not existing_role:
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
            await session.flush()
            logger.info("Seeded master_roles")

            # 3. Master permission menu
            for row in PERMISSIONS_DATA:
                name, display_name, desc, category, url_pattern, http_method, is_menu, icon, sort_order = row[:9]
                code, resource, action = row[9:12] if len(row) >= 12 else (None, None, None)
                stmt = select(MasterPermissionMenu).where(MasterPermissionMenu.name == name)
                r = await session.execute(stmt)
                if r.scalars().first() is None:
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
            await session.flush()
            stmt = select(MasterPermissionMenu)
            result = await session.execute(stmt)
            perm_by_name = {p.name: p.id for p in result.scalars().all()}
            logger.info("Seeded master_permission_menu")

            # 4. Workspace roles for Platform
            ws_role_by_master = {}
            for role_key, master_role_id in SYSTEM_ROLE_IDS.items():
                stmt = (
                    select(WorkspaceRole)
                    .where(WorkspaceRole.workspace_id == PLATFORM_WORKSPACE_ID)
                    .where(WorkspaceRole.master_role_id == master_role_id)
                )
                r = await session.execute(stmt)
                wr = r.scalars().first()
                if not wr:
                    wr = WorkspaceRole(
                        workspace_id=PLATFORM_WORKSPACE_ID,
                        master_role_id=master_role_id,
                        is_system_role=True,
                    )
                    session.add(wr)
                    await session.flush()
                ws_role_by_master[role_key] = wr.id
            logger.info("Seeded workspace_roles for Platform")

            # 5. Role-permission mappings (workspace_role -> permission)
            for role_key, perm_names in ROLE_PERMISSIONS.items():
                ws_role_id = ws_role_by_master[role_key]
                for perm_name in perm_names:
                    perm_id = perm_by_name.get(perm_name)
                    if not perm_id:
                        continue
                    stmt = (
                        select(RolePermissionMenuMapping)
                        .where(RolePermissionMenuMapping.workspace_role_id == ws_role_id)
                        .where(RolePermissionMenuMapping.permission_id == perm_id)
                    )
                    r = await session.execute(stmt)
                    if r.scalars().first() is None:
                        mapping = RolePermissionMenuMapping(
                            workspace_role_id=ws_role_id,
                            permission_id=perm_id,
                        )
                        session.add(mapping)
            await session.flush()
            logger.info("Seeded role_permission_menu_mapping")

            # 6. Master theme variants
            theme_data = [
                ("light", "Light", "Default light theme", ColorThemeBundleType.light),
                ("dark", "Dark", "Dark theme", ColorThemeBundleType.dark),
                ("auto", "Auto", "Follow system", ColorThemeBundleType.auto),
            ]
            for name, display_name, desc, color_type in theme_data:
                stmt = select(MasterThemeVariant).where(MasterThemeVariant.name == name)
                r = await session.execute(stmt)
                if r.scalars().first() is None:
                    t = MasterThemeVariant(
                        name=name,
                        display_name=display_name,
                        description=desc,
                        color_theme_bundle_type=color_type,
                    )
                    session.add(t)
            await session.flush()
            logger.info("Seeded master_theme_variants")

            # 7. Master layout variants
            layout_data = [
                ("modern", "Modern", "Modern layout", LayoutVariants.modern),
                ("compact", "Compact", "Compact layout", LayoutVariants.compact),
                ("classic", "Classic", "Classic layout", LayoutVariants.classic),
            ]
            for name, display_name, desc, layout_type in layout_data:
                stmt = select(MasterLayoutVariant).where(MasterLayoutVariant.name == name)
                r = await session.execute(stmt)
                if r.scalars().first() is None:
                    lv = MasterLayoutVariant(
                        name=name,
                        display_name=display_name,
                        description=desc,
                        layout_variant=layout_type,
                    )
                    session.add(lv)
            await session.flush()
            logger.info("Seeded master_layout_variants")

            # 8. Builders
            builder_types = [
                (BuilderType.report, "Report Builder", "KPI dashboards, aggregations, trend reports"),
                (BuilderType.analyst, "Analysis Builder", "Pattern detection, risk analysis, anomaly detection"),
                (BuilderType.domain, "Domain Expert Builder", "Industry templates, domain vocabulary"),
            ]
            for bt, name, desc in builder_types:
                stmt = select(Builder).where(Builder.type == bt)
                r = await session.execute(stmt)
                if r.scalars().first() is None:
                    b = Builder(
                        name=name,
                        type=bt,
                        version="1.0",
                        status="active",
                        description=desc,
                    )
                    session.add(b)
            await session.flush()
            logger.info("Seeded builders")

            await session.commit()
            logger.info("Database seed complete")

        except Exception as e:
            await session.rollback()
            logger.error(f"Seed failed: {e}", exc_info=True)
            raise
