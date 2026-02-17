"""
Seed script to populate menu items and role-permission mappings.

This script:
1. Creates/updates menu items in master_permission_menu
2. Creates role-permission mappings in role_permission_menu_mapping

Run from backend directory: python dev_test_files/seed_menu_permissions.py
"""
import asyncio
import sys
from pathlib import Path

# Add parent directory to path to import backend modules
sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy import select, delete
from models import MasterRole, MasterPermissionMenu, RolePermissionMenuMapping
from config import settings
import uuid

async def seed_menu_permissions():
    # Replace psycopg2 with asyncpg in URL
    db_url = settings.database_url.replace('postgresql://', 'postgresql+asyncpg://')

    engine = create_async_engine(db_url, echo=False)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with async_session() as session:
        print("Starting menu permissions seed...")

        # Get all master roles
        result = await session.execute(select(MasterRole))
        master_roles = {role.name: role for role in result.scalars().all()}

        print(f"\nFound {len(master_roles)} master roles")
        for role_name in master_roles:
            print(f"   - {role_name}")

        # Get all workspace_roles (includes all workspaces)
        from models import WorkspaceRole
        result = await session.execute(
            select(WorkspaceRole)
            .where(WorkspaceRole.is_system_role == True)
        )
        workspace_roles = result.scalars().all()
        print(f"\nFound {len(workspace_roles)} workspace_roles across all workspaces")

        # Define menu items (frontend routes)
        menu_items_data = [
            # Common
            {"name": "Dashboard", "url_pattern": "/", "icon": "dashboard", "category": "common", "order": 1},

            # Studio
            {"name": "Agents", "url_pattern": "/agents/*", "icon": "bot", "category": "studio", "order": 10},
            {"name": "Templates", "url_pattern": "/templates/*", "icon": "library", "category": "studio", "order": 11},
            {"name": "Library", "url_pattern": "/library/*", "icon": "library", "category": "studio", "order": 12},
            {"name": "Executions", "url_pattern": "/executions/*", "icon": "server", "category": "studio", "order": 13},

            # Developer
            {"name": "Schema", "url_pattern": "/schema/*", "icon": "database", "category": "developer", "order": 20},
            {"name": "Database", "url_pattern": "/database/*", "icon": "database", "category": "developer", "order": 21},
            {"name": "API Keys", "url_pattern": "/api-keys/*", "icon": "key", "category": "developer", "order": 22},

            # Administration
            {"name": "Consumers", "url_pattern": "/consumers/*", "icon": "building", "category": "admin", "order": 30},
            {"name": "Workspaces", "url_pattern": "/workspaces/*", "icon": "building", "category": "admin", "order": 31},
            {"name": "Users", "url_pattern": "/users/*", "icon": "users", "category": "admin", "order": 32},
            {"name": "Roles", "url_pattern": "/roles/*", "icon": "shield", "category": "admin", "order": 33},
        ]

        print(f"\nClearing existing menu items...")
        await session.execute(delete(MasterPermissionMenu))
        await session.commit()

        print(f"Creating {len(menu_items_data)} menu items...")
        menu_items = {}
        for data in menu_items_data:
            menu_item = MasterPermissionMenu(
                id=uuid.uuid4(),
                name=data["name"],
                display_name=data["name"],
                url_pattern=data["url_pattern"],
                icon=data["icon"],
                menu_category=data["category"],
                is_menu_item=True,
                sort_order=data["order"]
            )
            session.add(menu_item)
            menu_items[data["name"]] = menu_item
            print(f"   [OK] {data['name']} ({data['url_pattern']})")

        await session.commit()

        # Define role-permission mappings
        role_permissions = {
            "platform_admin": [
                # Platform admin sees ALL menus (business-level functionality)
                "Dashboard", "Agents", "Templates", "Library", "Executions",
                "Schema", "Database", "API Keys",
                "Consumers", "Workspaces", "Users", "Roles"
            ],
            "consumer_admin": [
                # Consumer admin sees everything EXCEPT Consumers (can be assigned later)
                "Dashboard", "Agents", "Templates", "Library", "Executions",
                "Schema", "Database", "API Keys",
                "Workspaces", "Users", "Roles"
            ],
            "workspace_admin": [
                # Workspace admin: NO Consumers, NO developer menus (Schema, Database, API Keys)
                "Dashboard", "Agents", "Templates", "Library", "Executions",
                "Workspaces", "Users", "Roles"
            ],
            "workspace_user": [
                # Workspace user: NO Consumers, NO Workspaces, NO developer menus (Schema, Database, API Keys)
                "Dashboard", "Agents", "Templates", "Library", "Executions"
            ]
        }

        print(f"\nClearing existing role-permission mappings...")
        await session.execute(delete(RolePermissionMenuMapping))
        await session.commit()

        print(f"\nCreating role-permission mappings for all workspace_roles...")
        total_mappings = 0

        # Group workspace_roles by master_role_name
        from collections import defaultdict
        ws_roles_by_master = defaultdict(list)
        for ws_role in workspace_roles:
            master_role = next((mr for mr in master_roles.values() if mr.id == ws_role.master_role_id), None)
            if master_role:
                ws_roles_by_master[master_role.name].append(ws_role)

        # Create mappings for each workspace_role based on its master_role permissions
        for role_name, menu_names in role_permissions.items():
            ws_roles_list = ws_roles_by_master.get(role_name, [])
            if not ws_roles_list:
                print(f"   [WARN] No workspace_roles found for '{role_name}', skipping...")
                continue

            print(f"\n   {role_name} ({len(ws_roles_list)} workspace_roles):")

            # For each workspace_role of this type, create the same permission mappings
            for ws_role in ws_roles_list:
                for menu_name in menu_names:
                    menu_item = menu_items.get(menu_name)
                    if not menu_item:
                        continue

                    mapping = RolePermissionMenuMapping(
                        workspace_role_id=ws_role.id,
                        permission_id=menu_item.id
                    )
                    session.add(mapping)
                    total_mappings += 1

            print(f"      [OK] Created {len(menu_names)} x {len(ws_roles_list)} = {len(menu_names) * len(ws_roles_list)} mappings")

        await session.commit()

        print(f"\nSeed completed!")
        print(f"   - {len(menu_items)} menu items created")
        print(f"   - {total_mappings} role-permission mappings created")

        # Verify
        print(f"\nVerification:")
        for role_name, ws_roles_list in ws_roles_by_master.items():
            if ws_roles_list:
                # Sample the first workspace_role
                sample_ws_role = ws_roles_list[0]
                result = await session.execute(
                    select(RolePermissionMenuMapping)
                    .where(RolePermissionMenuMapping.workspace_role_id == sample_ws_role.id)
                )
                count = len(result.scalars().all())
                print(f"   - {role_name}: {count} menu items per workspace_role")

        print("\nDone! You can now login and see the menus.")

if __name__ == "__main__":
    asyncio.run(seed_menu_permissions())
