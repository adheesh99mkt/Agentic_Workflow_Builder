"""
Script to populate workspace.consumer_id field

This script finds the consumer_admin user in each workspace
and sets that workspace's consumer_id to that user's ID.

Usage: python populate_consumer_ids.py
"""
import asyncio
from sqlalchemy import select, update
from sqlalchemy.orm import joinedload
from database import get_db
from models import User, Workspace, WorkspaceRole, MasterRole


async def populate_consumer_ids():
    """Populate consumer_id field in workspaces table"""
    async for db in get_db():
        print("\n=== POPULATING CONSUMER_ID FIELDS ===\n")

        # Get consumer_admin master_role
        stmt = select(MasterRole).where(MasterRole.name == "consumer_admin")
        result = await db.execute(stmt)
        consumer_admin_role = result.scalar_one_or_none()

        if not consumer_admin_role:
            print("ERROR: consumer_admin master_role not found!")
            return

        print(f"Found consumer_admin master_role: {consumer_admin_role.id}\n")

        # Get all workspaces
        stmt = select(Workspace).order_by(Workspace.name)
        result = await db.execute(stmt)
        workspaces = result.scalars().all()

        print(f"Processing {len(workspaces)} workspaces...\n")

        updated_count = 0

        for workspace in workspaces:
            print(f"Workspace: {workspace.name} (ID: {workspace.id})")
            print(f"  Current consumer_id: {workspace.consumer_id}")

            # Find consumer_admin user in this workspace
            stmt = (
                select(User)
                .join(WorkspaceRole, User.workspace_role_id == WorkspaceRole.id)
                .where(
                    User.workspace_id == workspace.id,
                    WorkspaceRole.master_role_id == consumer_admin_role.id
                )
                .limit(1)
            )
            result = await db.execute(stmt)
            consumer_user = result.scalar_one_or_none()

            if consumer_user:
                print(f"  Found consumer_admin: {consumer_user.email} (ID: {consumer_user.id})")

                # Update workspace.consumer_id
                workspace.consumer_id = consumer_user.id
                db.add(workspace)
                updated_count += 1
                print(f"  ✓ Updated consumer_id to {consumer_user.id}")
            else:
                print(f"  ⚠ No consumer_admin user found in this workspace")

            print()

        # Commit all changes
        await db.commit()

        print(f"\n=== SUMMARY ===")
        print(f"Total workspaces: {len(workspaces)}")
        print(f"Updated: {updated_count}")
        print(f"Skipped (no consumer_admin): {len(workspaces) - updated_count}")
        print("\n=== DONE ===\n")

        # Show updated workspaces
        print("\n=== VERIFICATION ===\n")
        stmt = select(Workspace).order_by(Workspace.name)
        result = await db.execute(stmt)
        workspaces = result.scalars().all()

        for t in workspaces:
            print(f"{t.name}: consumer_id = {t.consumer_id}")

        break  # Exit after first db session


if __name__ == "__main__":
    asyncio.run(populate_consumer_ids())
