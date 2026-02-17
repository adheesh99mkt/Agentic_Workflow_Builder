"""
Setup script for Platform Admin.

This script:
1. Connects to Keycloak to get the user's keycloak_id
2. Creates a dedicated "Platform" workspace
3. Creates a platform-level workspace_role inside that workspace
4. Assigns all permissions to the workspace role
5. Creates/updates the user as platform admin

Usage:
    python setup_platform_admin.py
"""

import asyncio
import uuid
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy import select

from models import (
    User,
    UserRole,
    MasterRole,
    WorkspaceRole,
    MasterPermissionMenu,
    RolePermissionMenuMapping,
    Workspace,   # ✅ IMPORTANT
)
from config import settings
from services.keycloak_client import KeycloakManager


async def setup_platform_admin():
    print("=" * 80)
    print("PLATFORM ADMIN SETUP")
    print("=" * 80)

    db_url = settings.database_url.replace(
        "postgresql://", "postgresql+asyncpg://"
    )
    engine = create_async_engine(db_url, echo=False)
    async_session = sessionmaker(
        engine, class_=AsyncSession, expire_on_commit=False
    )

    async with async_session() as session:

        # ------------------------------------------------------------------
        # 1️⃣ Get Keycloak User
        # ------------------------------------------------------------------
        print("\n[1/7] Connecting to Keycloak...")
        kc = KeycloakManager()

        keycloak_users = kc.admin.get_users({"username": "SGSadmin"})
        if not keycloak_users:
            print("[ERROR] SGSadmin not found in Keycloak.")
            return

        keycloak_user = keycloak_users[0]
        keycloak_id = uuid.UUID(keycloak_user["id"])
        email = keycloak_user.get("email", "admin@platform.com")
        first_name = keycloak_user.get("firstName", "Platform")
        last_name = keycloak_user.get("lastName", "Admin")
        name = f"{first_name} {last_name}"

        print(f"[OK] Found Keycloak user: {email}")

        # ------------------------------------------------------------------
        # 2️⃣ Get/Create Master Role
        # ------------------------------------------------------------------
        print("\n[2/7] Getting master role...")
        result = await session.execute(
            select(MasterRole).where(MasterRole.name == "workspace")
        )
        master_role = result.scalar_one_or_none()

        if not master_role:
            master_role = MasterRole(
                id=uuid.uuid4(),
                name="workspace",
                display_name="Platform Administrator",
                description="Full platform access",
                keycloak_role_name="workspace",
                is_system_role=True,
                hierarchy_level=1,
            )
            session.add(master_role)
            await session.commit()
            await session.refresh(master_role)
            print("[OK] Created master role")

        # ------------------------------------------------------------------
        # 3️⃣ Create/Get Platform Workspace
        # ------------------------------------------------------------------
        print("\n[3/7] Getting/creating Platform workspace...")

        result = await session.execute(
            select(Workspace).where(Workspace.name == "Platform")
        )
        platform_workspace = result.scalar_one_or_none()

        if not platform_workspace:
            platform_workspace = Workspace(
                id=uuid.uuid4(),
                name="Platform",
                description="System level workspace",
                is_active=True,
            )
            session.add(platform_workspace)
            await session.commit()
            await session.refresh(platform_workspace)
            print(f"[OK] Created Platform workspace: {platform_workspace.id}")
        else:
            print(f"[OK] Found Platform workspace: {platform_workspace.id}")

        # ------------------------------------------------------------------
        # 4️⃣ Create/Get Workspace Role (inside Platform workspace)
        # ------------------------------------------------------------------
        print("\n[4/7] Getting/creating platform workspace role...")

        result = await session.execute(
            select(WorkspaceRole).where(
                WorkspaceRole.workspace_id == platform_workspace.id,
                WorkspaceRole.master_role_id == master_role.id,
                WorkspaceRole.is_system_role == True,
            )
        )
        platform_workspace_role = result.scalar_one_or_none()

        if not platform_workspace_role:
            platform_workspace_role = WorkspaceRole(
                id=uuid.uuid4(),
                workspace_id=platform_workspace.id,  # ✅ NOT NULL
                master_role_id=master_role.id,
                is_system_role=True,
            )
            session.add(platform_workspace_role)
            await session.commit()
            await session.refresh(platform_workspace_role)
            print(f"[OK] Created workspace role: {platform_workspace_role.id}")
        else:
            print(f"[OK] Found workspace role: {platform_workspace_role.id}")

        # ------------------------------------------------------------------
        # 5️⃣ Assign ALL Permissions
        # ------------------------------------------------------------------
        # ------------------------------------------------------------------
    # 5️⃣ Assign ALL Permissions (Safe - No Duplicates)
    # ------------------------------------------------------------------
    print("\n[5/7] Assigning all permissions...")

    # Get all permissions
    result = await session.execute(select(MasterPermissionMenu))
    all_permissions = result.scalars().all()

    # Get existing mappings
    result = await session.execute(
        select(RolePermissionMenuMapping.permission_id).where(
            RolePermissionMenuMapping.workspace_role_id
            == platform_workspace_role.id
        )
    )
    existing_permission_ids = {row[0] for row in result.all()}

    new_mappings = 0

    for perm in all_permissions:
        if perm.id not in existing_permission_ids:
            mapping = RolePermissionMenuMapping(
                id=uuid.uuid4(),  # Important if your model requires id
                workspace_role_id=platform_workspace_role.id,
                permission_id=perm.id,
            )
            session.add(mapping)
            new_mappings += 1

    if new_mappings > 0:
        await session.commit()

    print(f"[OK] Added {new_mappings} new permissions")
    print(f"[OK] Total permissions: {len(existing_permission_ids) + new_mappings}")


    # ------------------------------------------------------------------
    # 6️⃣ Create/Update User
    # ------------------------------------------------------------------
    print("\n[6/7] Creating/updating user...")

    result = await session.execute(
        select(User).where(User.keycloak_id == keycloak_id)
    )
    existing_user = result.scalar_one_or_none()

    if existing_user:
        existing_user.workspace_id = platform_workspace.id
        existing_user.workspace_role_id = platform_workspace_role.id
        existing_user.auth_role_id = master_role.id
        existing_user.auth_role = UserRole.platform_admin
        existing_user.is_active = True

        await session.commit()
        user = existing_user
        print("[OK] Updated existing user")

    else:
        user = User(
            id=uuid.uuid4(),
            workspace_id=platform_workspace.id,  # nullable=True but we assign Platform workspace
            keycloak_id=keycloak_id,
            email=email,
            name=name,
            workspace_role_id=platform_workspace_role.id,  # REQUIRED
            auth_role_id=master_role.id,                  # Legacy FK
            auth_role=UserRole.platform_admin,                   # Enum value
            is_active=True,
            email_verified=True,
        )

        session.add(user)
        await session.commit()
        await session.refresh(user)
        print("[OK] Created new user")



        # ------------------------------------------------------------------
        # 7️⃣ Assign Keycloak Role
        # ------------------------------------------------------------------
        print("\n[7/7] Assigning Keycloak role...")

        realm_roles = kc.admin.get_realm_roles()
        platform_role = next(
            (r for r in realm_roles if r["name"] == "platform_admin"),
            None,
        )

        if platform_role:
            kc.admin.assign_realm_roles(
                user_id=str(keycloak_id),
                roles=[platform_role],
            )
            print("[OK] Keycloak role assigned")
        else:
            print("[WARN] 'workspace' realm role not found in Keycloak")

        print("\n" + "=" * 80)
        print("[SUCCESS] Platform Admin Setup Complete")
        print("=" * 80)


if __name__ == "__main__":
    asyncio.run(setup_platform_admin())
