"""
Diagnostic script to check user role data in database
"""
import asyncio
from sqlalchemy import select, func
from sqlalchemy.orm import joinedload
from database import get_db
from models import User, WorkspaceRole, MasterRole, Workspace


async def check_user_roles():
    """Check what users exist and their role relationships"""
    async for db in get_db():
        print("\n=== DATABASE DIAGNOSTIC ===\n")

        # 1. Check total users
        stmt = select(func.count(User.id))
        result = await db.execute(stmt)
        total_users = result.scalar()
        print(f"Total users in database: {total_users}")

        # 2. Check users with workspace_role_id
        stmt = select(func.count(User.id)).where(User.workspace_role_id.isnot(None))
        result = await db.execute(stmt)
        users_with_workspace_role = result.scalar()
        print(f"Users with workspace_role_id: {users_with_workspace_role}")

        # 3. Check users without workspace_role_id
        stmt = select(func.count(User.id)).where(User.workspace_role_id.is_(None))
        result = await db.execute(stmt)
        users_without_workspace_role = result.scalar()
        print(f"Users WITHOUT workspace_role_id (NULL): {users_without_workspace_role}")

        # 4. Get all users with full details
        print("\n=== ALL USERS WITH ROLE DETAILS ===\n")
        stmt = (
            select(User)
            .options(
                joinedload(User.workspace_role).joinedload(WorkspaceRole.master_role)
            )
            .order_by(User.email)
        )
        result = await db.execute(stmt)
        users = result.unique().scalars().all()

        for u in users:
            print(f"User: {u.email}")
            print(f"  ID: {u.id}")
            print(f"  Workspace ID: {u.workspace_id}")
            print(f"  workspace_role_id: {u.workspace_role_id}")
            if u.workspace_role:
                print(f"  WorkspaceRole exists: ID={u.workspace_role.id}")
                print(f"    is_system_role: {u.workspace_role.is_system_role}")
                print(f"    master_role_id: {u.workspace_role.master_role_id}")
                if u.workspace_role.master_role:
                    print(f"    MasterRole: {u.workspace_role.master_role.name}")
                else:
                    print(f"    MasterRole: NULL!")
            else:
                print(f"  WorkspaceRole: NULL")
            print()

        # 5. Check master roles
        print("\n=== MASTER ROLES ===\n")
        stmt = select(MasterRole).order_by(MasterRole.name)
        result = await db.execute(stmt)
        master_roles = result.scalars().all()

        for mr in master_roles:
            print(f"MasterRole: {mr.name} (ID: {mr.id})")

        # 6. Check workspace roles
        print("\n=== WORKSPACE ROLES ===\n")
        stmt = (
            select(WorkspaceRole)
            .options(joinedload(WorkspaceRole.master_role))
            .order_by(WorkspaceRole.workspace_id)
        )
        result = await db.execute(stmt)
        workspace_roles = result.unique().scalars().all()

        for wr in workspace_roles:
            print(f"WorkspaceRole ID: {wr.id}")
            print(f"  Workspace ID: {wr.workspace_id}")
            print(f"  is_system_role: {wr.is_system_role}")
            print(f"  master_role_id: {wr.master_role_id}")
            if wr.master_role:
                print(f"  MasterRole name: {wr.master_role.name}")
            else:
                print(f"  MasterRole: NULL!")
            print()

        # 7. Check workspaces with consumer_id
        print("\n=== WORKSPACES ===\n")
        stmt = select(Workspace).order_by(Workspace.name)
        result = await db.execute(stmt)
        workspaces = result.scalars().all()

        for t in workspaces:
            print(f"Workspace: {t.name} (ID: {t.id})")
            print(f"  consumer_id: {t.consumer_id}")
            print()

        # 8. Count users by master_role name
        print("\n=== USERS BY MASTER ROLE ===\n")
        stmt = (
            select(
                MasterRole.name,
                func.count(User.id).label('user_count')
            )
            .select_from(User)
            .join(WorkspaceRole, User.workspace_role_id == WorkspaceRole.id)
            .join(MasterRole, WorkspaceRole.master_role_id == MasterRole.id)
            .group_by(MasterRole.name)
        )
        result = await db.execute(stmt)
        role_counts = result.all()

        for role_name, count in role_counts:
            print(f"{role_name}: {count} users")

        print("\n=== END DIAGNOSTIC ===\n")


if __name__ == "__main__":
    asyncio.run(check_user_roles())
