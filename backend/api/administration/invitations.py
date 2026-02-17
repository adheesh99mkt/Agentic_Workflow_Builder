"""
User Invitation API with Role Toggle

Handles creating Keycloak users and sending invitations with:
- Role toggle: ADMIN (workspace_admin) or USER (workspace_user)
- Parent workspace selection for USER role
- Hierarchical validation (who can invite whom)
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel, EmailStr
import uuid
from typing import Optional

from backend.database import get_db, set_workspace_context
from backend.models import User, Workspace, MasterRole, WorkspaceRole, RolePermissionMenuMapping
from backend.middleware.auth import get_current_user, TokenData
from backend.services.profile import keycloak_client_service
from backend.config import settings
from backend.scripts.setup_menu_system import _setup_new_workspace_roles
import logging

logger = logging.getLogger(__name__)

invitations_router = APIRouter(prefix='/invitations', tags=['invitations'])


# ============================================================
# REQUEST/RESPONSE MODELS
# ============================================================

class InviteUserRequest(BaseModel):
    email: EmailStr
    name: str
    password: str  # Temporary password (user can change later)
    is_user_role: bool  # Toggle: False = ADMIN (workspace_admin), True = USER (workspace_user)
    parent_workspace_admin_id: Optional[uuid.UUID] = None  # Required if is_user_role=True


class InviteUserResponse(BaseModel):
    message: str
    user_id: uuid.UUID
    keycloak_id: uuid.UUID
    role: str  # 'workspace_admin' or 'workspace_user'
    workspace_name: str


# ============================================================
# HELPER FUNCTIONS
# ============================================================

async def get_user_master_role(db: AsyncSession, user_id: str) -> Optional[MasterRole]:
    """Get user's master_role from workspace_role"""
    stmt = select(User).where(User.keycloak_id == user_id)
    result = await db.execute(stmt)
    user = result.scalars().first()

    if not user:
        return None

    stmt = select(WorkspaceRole).where(WorkspaceRole.id == user.workspace_role_id)
    result = await db.execute(stmt)
    workspace_role = result.scalars().first()

    if not workspace_role or not workspace_role.master_role_id:
        return None

    stmt = select(MasterRole).where(MasterRole.id == workspace_role.master_role_id)
    result = await db.execute(stmt)
    return result.scalars().first()


async def validate_invitation_permission(
    inviter_master_role: MasterRole,
    target_role_name: str,
    inviter_workspace_id: uuid.UUID,
    parent_workspace_admin_id: Optional[uuid.UUID],
    db: AsyncSession
) -> None:
    """
    Validate if inviter can invite the target role.

    Rules:
    - platform_admin: Can invite anyone (but shouldn't use this endpoint)
    - consumer_admin: Can invite workspace_admin and workspace_user
    - workspace_admin: Can invite workspace_user ONLY
    - workspace_user: Cannot invite anyone
    """
    inviter_role = inviter_master_role.name

    if inviter_role == "workspace_user":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Workspace users cannot invite other users"
        )

    if inviter_role == "workspace_admin":
        # Can only invite workspace_user
        if target_role_name != "workspace_user":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Workspace admins can only invite workspace users"
            )

        # parent_workspace_admin_id must be the inviter's own ID
        # (workspace_admin can only add users to their own workspace)
        if parent_workspace_admin_id:
            stmt = select(User).where(User.id == parent_workspace_admin_id)
            result = await db.execute(stmt)
            parent_user = result.scalars().first()

            if not parent_user or parent_user.keycloak_id != inviter_master_role.id:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Invalid parent workspace admin"
                )

    elif inviter_role == "consumer_admin":
        # Can invite workspace_admin and workspace_user
        if target_role_name not in ["workspace_admin", "workspace_user"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Consumer admins can only invite workspace_admin or workspace_user"
            )

        # For workspace_user, parent_workspace_admin_id is required
        if target_role_name == "workspace_user" and not parent_workspace_admin_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="parent_workspace_admin_id required when inviting workspace_user"
            )


# ============================================================
# INVITATION ENDPOINT
# ============================================================

@invitations_router.post("/invite", response_model=InviteUserResponse)
async def invite_user(
    invite_data: InviteUserRequest,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """
    Invite a new user to the platform.

    Flow:
    1. Validate inviter's permission to invite the selected role
    2. Determine target role (workspace_admin or workspace_user)
    3. Create user in Keycloak
    4. Assign Keycloak role
    5. Get/create workspace_roles for workspace
    6. Assign user to workspace_role
    7. Create user in database
    8. Return success

    Role Toggle:
    - is_user_role = False → workspace_admin (ADMIN)
    - is_user_role = True → workspace_user (USER) + requires parent_workspace_admin_id
    """
    try:
        # STEP 1: Get inviter's master role and validate permission
        inviter_master_role = await get_user_master_role(db, current_user.user_id)

        if not inviter_master_role:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Could not determine inviter's role"
            )

        # Determine target role based on toggle
        target_role_name = "workspace_user" if invite_data.is_user_role else "workspace_admin"

        # Validate inviter can invite this role
        await validate_invitation_permission(
            inviter_master_role,
            target_role_name,
            uuid.UUID(current_user.workspace_id) if current_user.workspace_id else None,
            invite_data.parent_workspace_admin_id,
            db
        )

        # STEP 2: Get target master_role
        stmt = select(MasterRole).where(MasterRole.name == target_role_name)
        result = await db.execute(stmt)
        target_master_role = result.scalars().first()

        if not target_master_role:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Role '{target_role_name}' not found"
            )

        # STEP 3: Get inviter's workspace
        if not current_user.workspace_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Workspace context required"
            )

        stmt = select(Workspace).where(Workspace.id == uuid.UUID(current_user.workspace_id))
        result = await db.execute(stmt)
        workspace = result.scalars().first()

        if not workspace:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Workspace not found"
            )

        # STEP 4: Check if user already exists
        stmt = select(User).where(User.email == invite_data.email)
        result = await db.execute(stmt)
        existing_user = result.scalars().first()

        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User with this email already exists"
            )

        # STEP 5: Create user in Keycloak
        try:
            kc_user_id_str = keycloak_client_service.create_user(
                email=invite_data.email,
                password=invite_data.password,
                first_name=invite_data.name.split()[0] if invite_data.name else "",
                last_name=" ".join(invite_data.name.split()[1:]) if len(invite_data.name.split()) > 1 else ""
            )
            kc_user_uuid = uuid.UUID(kc_user_id_str)
            logger.info(f"Created Keycloak user: {invite_data.email} (ID: {kc_user_uuid})")

        except Exception as e:
            await db.rollback()
            logger.error(f"Failed to create Keycloak user: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to create user account: {str(e)}"
            )

        # STEP 6: Assign Keycloak role (Mandatory - exactly one client role)
        try:
            # Validate that the role is one of the allowed client roles
            allowed_client_roles = ['consumer_admin', 'workspace_admin', 'workspace_user']
            if target_master_role.keycloak_role_name not in allowed_client_roles:
                raise ValueError(f"Invalid client role: {target_master_role.keycloak_role_name}. Must be one of: {allowed_client_roles}")
            
            # Assign the client role from backend-client in ai-platform realm
            role_assigned = keycloak_client.assign_client_role(
                user_id=str(kc_user_uuid),
                role_name=target_master_role.keycloak_role_name
            )
            
            if not role_assigned:
                raise Exception(f"Failed to assign client role '{target_master_role.keycloak_role_name}'")
                
            logger.info(f"✅ Assigned mandatory client role '{target_master_role.keycloak_role_name}' from '{settings.keycloak_backend_client_id}' to {invite_data.email} in realm '{settings.keycloak_realm}'")

        except Exception as e:
            # Rollback Keycloak user creation
            try:
                keycloak_client.admin.delete_user(str(kc_user_uuid))
            except:
                pass
            await db.rollback()
            logger.error(f"❌ Failed to assign mandatory Keycloak client role: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to assign mandatory user role: {str(e)}"
            )

        # STEP 7: Get/create workspace_role for target role
        stmt = select(WorkspaceRole).where(
            WorkspaceRole.workspace_id == workspace.id,
            WorkspaceRole.master_role_id == target_master_role.id,
            WorkspaceRole.is_system_role == True
        )
        result = await db.execute(stmt)
        workspace_role = result.scalars().first()

        if not workspace_role:
            # Create workspace_role if not exists
            workspace_role = WorkspaceRole(
                workspace_id=workspace.id,
                master_role_id=target_master_role.id,
                is_system_role=True
            )
            db.add(workspace_role)
            await db.flush()

            # Copy permissions from a reference workspace_role
            stmt = select(WorkspaceRole).where(
                WorkspaceRole.master_role_id == target_master_role.id,
                WorkspaceRole.is_system_role == True,
                WorkspaceRole.id != workspace_role.id
            ).limit(1)
            result = await db.execute(stmt)
            reference_workspace_role = result.scalars().first()

            if reference_workspace_role:
                stmt = select(RolePermissionMenuMapping.permission_id).where(
                    RolePermissionMenuMapping.workspace_role_id == reference_workspace_role.id
                )
                result = await db.execute(stmt)
                permission_ids = [row[0] for row in result.fetchall()]

                for perm_id in permission_ids:
                    mapping = RolePermissionMenuMapping(
                        workspace_role_id=workspace_role.id,
                        permission_id=perm_id
                    )
                    db.add(mapping)

            logger.info(f"Created workspace_role for {target_role_name} in workspace {workspace.name}")

        # STEP 8: Create user in database
        new_user = User(
            keycloak_id=kc_user_uuid,
            email=invite_data.email,
            name=invite_data.name,
            role_id=target_master_role.id,  # LEGACY
            workspace_role_id=workspace_role.id,  # PRIMARY
            workspace_id=workspace.id,
            is_active=True
        )

        db.add(new_user)
        await db.commit()
        await db.refresh(new_user)

        # Set up menu mappings for the new user's workspace if needed
        try:
            from setup_menu_system import _setup_new_workspace_roles
            from sqlalchemy import create_engine
            from sqlalchemy.orm import sessionmaker
            
            # Create a separate sync session for menu setup
            sync_engine = create_engine(settings.database_url, echo=False)
            SyncSession = sessionmaker(bind=sync_engine)
            sync_session = SyncSession()
            
            try:
                _setup_new_workspace_roles(sync_session, workspace.id)
                logger.info(f"Menu mappings set up for workspace: {workspace.name}")
            finally:
                sync_session.close()
                sync_engine.dispose()
        except Exception as menu_err:
            logger.error(f"Failed to set up menu mappings for workspace {workspace.name}: {menu_err}")
            # Don't fail the invitation if menu setup fails

        logger.info(f"User invited successfully: {new_user.email} (Role: {target_role_name})")

        # STEP 9: Return success
        return InviteUserResponse(
            message=f"Invitation sent to {invite_data.email}",
            user_id=new_user.id,
            keycloak_id=kc_user_uuid,
            role=target_role_name,
            workspace_name=workspace.name
        )

    except HTTPException:
        raise  # Re-raise HTTP exceptions
    except Exception as e:
        await db.rollback()
        logger.error(f"Invitation failed: {type(e).__name__}: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Invitation failed: {str(e)}"
        )


# ============================================================
# LIST TENANT ADMINS (For User Role Dropdown)
# ============================================================

class WorkspaceAdminResponse(BaseModel):
    id: uuid.UUID
    name: str
    email: str


@invitations_router.get("/workspace-admins", response_model=list[WorkspaceAdminResponse])
async def list_workspace_admins(
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """
    List all workspace_admins in the current user's workspace.

    Used for the parent workspace admin dropdown when inviting workspace_user.

    Only consumer_admin can access this endpoint.
    """
    try:
        # Get inviter's master role
        inviter_master_role = await get_user_master_role(db, current_user.user_id)

        if not inviter_master_role or inviter_master_role.name not in ["consumer_admin", "platform_admin"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only consumer admins can list workspace admins"
            )

        # Get workspace_admin master_role
        stmt = select(MasterRole).where(MasterRole.name == "workspace_admin")
        result = await db.execute(stmt)
        workspace_admin_role = result.scalars().first()

        if not workspace_admin_role:
            return []

        # Get all users with workspace_admin role in current workspace
        workspace_id = uuid.UUID(current_user.workspace_id) if current_user.workspace_id else None

        if not workspace_id:
            return []

        # Get workspace_roles for workspace_admin in this workspace
        stmt = select(WorkspaceRole).where(
            WorkspaceRole.workspace_id == workspace_id,
            WorkspaceRole.master_role_id == workspace_admin_role.id,
            WorkspaceRole.is_system_role == True
        )
        result = await db.execute(stmt)
        workspace_admin_workspace_roles = result.scalars().all()

        workspace_role_ids = [wr.id for wr in workspace_admin_workspace_roles]

        # Get users with these workspace_roles
        stmt = select(User).where(
            User.workspace_role_id.in_(workspace_role_ids),
            User.is_active == True
        )
        result = await db.execute(stmt)
        workspace_admins = result.scalars().all()

        return [
            WorkspaceAdminResponse(
                id=admin.id,
                name=admin.name or admin.email,
                email=admin.email
            )
            for admin in workspace_admins
        ]

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error listing workspace admins: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list workspace admins: {str(e)}"
        )
