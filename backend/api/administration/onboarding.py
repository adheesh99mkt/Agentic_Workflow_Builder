"""
Onboarding API Router
Handles user signup with proper Keycloak integration and role assignment.

Features:
- User registration with Keycloak authentication
- Workspace creation or joining
- Flexible role assignment (platform_admin, consumer_admin, workspace_admin, workspace_user)
- Email verification
- Menu system setup for new workspaces

The endpoint supports both creating new workspaces and joining existing ones,
with proper role-based access control integration.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional
import uuid

from backend.database import get_db
from backend.models import (
    Workspace, User, WorkspaceRole, MasterRole, UserRole,
    WorkspaceStatus, DBType, MasterPermissionMenu, RolePermissionMenuMapping
)
from backend.services.developer.encryption import encrypt_credentials
from backend.config import settings

import logging
logger = logging.getLogger(__name__)

# Permission names assigned to each master role for new workspaces.
# Must stay in sync with backend/scripts/seed.py ROLE_PERMISSIONS.
_ROLE_PERMISSIONS_MAP: dict[str, list[str]] = {
    "consumer_admin": [
        "view_dashboard", "view_studio", "view_agents", "create_agent", "update_agent",
        "delete_agent", "execute_agent", "view_templates", "manage_templates",
        "clone_template", "view_developer", "view_db_config", "manage_db_config",
        "view_db_schema", "analyze_schema", "view_api_key", "manage_api_key",
        "view_administration", "view_workspaces", "manage_workspaces", "view_users",
        "manage_users", "manage_user_permissions", "invite_workspace_admin",
        "invite_workspace_user", "view_profile", "manage_theme",
        "view_settings", "manage_account", "manage_security", "manage_notifications",
        "manage_preferences",
    ],
    "workspace_admin": [
        "view_dashboard", "view_studio", "view_agents", "create_agent", "update_agent",
        "delete_agent", "execute_agent", "view_templates", "manage_templates",
        "clone_template", "view_developer", "view_db_config", "manage_db_config",
        "view_db_schema", "analyze_schema", "view_api_key", "manage_api_key",
        "view_administration", "view_workspaces", "manage_workspaces", "view_users",
        "manage_users", "manage_user_permissions", "invite_workspace_user",
        "view_profile", "manage_theme",
        "view_settings", "manage_account", "manage_security", "manage_notifications",
        "manage_preferences",
    ],
    "workspace_user": [
        "view_dashboard", "view_studio", "view_agents", "execute_agent",
        "view_templates", "clone_template", "view_developer", "view_db_config",
        "view_db_schema", "view_api_key", "view_profile",
        "view_settings", "manage_account", "manage_security", "manage_notifications",
        "manage_preferences",
    ],
}


async def _seed_permission_mappings(db: AsyncSession, workspace_roles_by_name: dict[str, "WorkspaceRole"]) -> None:
    """
    Create RolePermissionMenuMapping entries for all workspace roles.
    Platform admin gets mappings for all permissions; others get role-specific sets.
    """
    try:
        # Fetch all permissions once
        all_perms_result = await db.execute(select(MasterPermissionMenu))
        all_perms = all_perms_result.scalars().all()
        perm_by_name: dict[str, "MasterPermissionMenu"] = {p.name: p for p in all_perms}

        for role_name, workspace_role in workspace_roles_by_name.items():
            if role_name == "platform_admin":
                # Platform admin: grant all permissions
                perm_names = list(perm_by_name.keys())
            else:
                perm_names = _ROLE_PERMISSIONS_MAP.get(role_name, [])

            for perm_name in perm_names:
                perm = perm_by_name.get(perm_name)
                if not perm:
                    logger.debug(f"Permission not found: {perm_name}")
                    continue
                mapping = RolePermissionMenuMapping(
                    workspace_role_id=workspace_role.id,
                    permission_id=perm.id,
                )
                db.add(mapping)

        await db.flush()
        logger.info(f"Seeded permission mappings for {len(workspace_roles_by_name)} workspace roles")
    except Exception as e:
        logger.error(f"Failed to seed permission mappings: {e}")

onboarding_router = APIRouter(prefix='/onboarding', tags=['onboarding'])

class SignupRequest(BaseModel):
    """Request model for user signup"""
    first_name: str
    last_name: str
    email: str
    password: str
    workspace_name: Optional[str] = None  # Required only for new workspace creation
    workspace_slug: Optional[str] = None  # Required only for new workspace creation
    role_id: Optional[str] = None  # workspace role ID from workspace_roles table
    workspace_id: Optional[str] = None  # for joining existing workspaces
    desired_role: Optional[str] = None  # Desired role name when creating new workspace ('workspace_admin', 'consumer_admin', etc.)

class SignupResponse(BaseModel):
    """Response model for successful signup"""
    user_id: str
    workspace_id: str
    role_assigned: str
    message: str

@onboarding_router.post("/signup", response_model=SignupResponse, status_code=status.HTTP_201_CREATED)
async def signup(
    request: SignupRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Complete signup process with Keycloak integration:
    
    For new workspace creation:
    - Creates workspace with all system roles
    - Creates user with specified or default role
    - Sets up menu permissions
    - Sends verification email
    
    For joining existing workspace:
    - Validates workspace exists
    - Assigns user to specified or default role
    - Sends verification email
    
    Role Assignment Logic:
    - platform_admin: Realm role in ai-platform realm
    - consumer_admin, workspace_admin, workspace_user: Client roles in backend-client
    """
    
    # 1. Validation
    if request.workspace_id:
        # Joining existing workspace - workspace details not required
        if request.workspace_name or request.workspace_slug:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="workspace_name and workspace_slug should not be provided when joining existing workspace"
            )
    else:
        # Creating new workspace - workspace details required
        if not request.workspace_name or not request.workspace_slug:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="workspace_name and workspace_slug are required for new workspace creation"
            )
        
        # Check if workspace slug already exists
        stmt = select(Workspace).where(Workspace.slug == request.workspace_slug)
        result = await db.execute(stmt)
        if result.scalars().first():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Workspace URL '{request.workspace_slug}' is already taken."
            )
    
    # Check if email already exists
    user_stmt = select(User).where(User.email == request.email)
    user_result = await db.execute(user_stmt)
    if user_result.scalars().first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This email address is already registered. Please login instead."
        )
    
    # 2. Create User in Keycloak
    try:
        from backend.services.profile.keycloak_client import keycloak_client_service as keycloak_client
        # Check if user exists in Keycloak
        existing_users = keycloak_client.admin.get_users({"email": request.email})
        if existing_users:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="This email address is already registered in our identity system."
            )
        
        kc_user_id_str = keycloak_client.create_user(
            email=request.email,
            first_name=request.first_name,
            last_name=request.last_name,
            password=request.password
        )
        kc_user_uuid = uuid.UUID(kc_user_id_str)
        
        # Determine the appropriate role to assign
        # Default to consumer_admin, but allow override via role_id
        selected_role_name = request.desired_role  # default
        is_realm_role = False
        
        # Get role information from database if role_id is provided
        if request.role_id:
            try:
                # Validate that role_id is a proper UUID
                if not isinstance(request.role_id, str) or len(request.role_id) != 36:
                    logger.warning(f"Invalid role_id format: {request.role_id}")
                else:
                    role_uuid = uuid.UUID(request.role_id)
                    stmt = select(WorkspaceRole).where(WorkspaceRole.id == role_uuid)
                    result = await db.execute(stmt)
                    provided_role = result.scalars().first()
                    if provided_role:
                        stmt = select(MasterRole).where(MasterRole.id == provided_role.master_role_id)
                        result = await db.execute(stmt)
                        master_role = result.scalars().first()
                        if master_role:
                            selected_role_name = master_role.keycloak_role_name
                            # platform_admin is the only realm role
                            is_realm_role = (master_role.name == "platform_admin")
            except (ValueError, Exception) as db_err:
                logger.warning(f"Failed to lookup role information: {db_err}")
                # Continue with default role assignment
        
        # Assign the appropriate role in Keycloak
        if is_realm_role:
            role_assigned = keycloak_client.assign_realm_role(kc_user_id_str, selected_role_name)
            logger.info(f"Assigned realm role '{selected_role_name}' to {request.email}")
        else:
            role_assigned = keycloak_client.assign_client_role(kc_user_id_str, selected_role_name)
            logger.info(f"Assigned client role '{selected_role_name}' to {request.email}")
            
        if not role_assigned:
            logger.warning(f"Failed to assign {selected_role_name} role to {request.email} in Keycloak")
            # Don't fail signup - the database role is more important
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Signup Keycloak Error: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to create account: {str(e)}"
        )
    
    # 3. Handle workspace and role assignment
    try:
        workspace_to_use = None
        workspace_role_to_assign = None
        assigned_role_name = None
        
        if request.workspace_id:
            # Join existing workspace
            workspace_uuid = uuid.UUID(request.workspace_id)
            stmt = select(Workspace).where(Workspace.id == workspace_uuid)
            result = await db.execute(stmt)
            workspace_to_use = result.scalars().first()
            
            if not workspace_to_use:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Workspace not found"
                )
            
            # Get workspace role
            if request.role_id:
                # Use specified role
                try:
                    # Validate that role_id is a proper UUID
                    if not isinstance(request.role_id, str) or len(request.role_id) != 36:
                        raise HTTPException(
                            status_code=status.HTTP_400_BAD_REQUEST,
                            detail="Invalid role_id format. Must be a valid UUID."
                        )
                    
                    role_uuid = uuid.UUID(request.role_id)
                    stmt = select(WorkspaceRole).where(
                        WorkspaceRole.id == role_uuid,
                        WorkspaceRole.workspace_id == workspace_uuid
                    )
                    result = await db.execute(stmt)
                    workspace_role_to_assign = result.scalars().first()
                    
                    if not workspace_role_to_assign:
                        raise HTTPException(
                            status_code=status.HTTP_400_BAD_REQUEST,
                            detail="Invalid workspace role for this workspace"
                        )
                except ValueError as e:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="Invalid role_id format. Must be a valid UUID."
                    )
            else:
                # Use default workspace_user role
                stmt = select(WorkspaceRole).join(MasterRole).where(
                    WorkspaceRole.workspace_id == workspace_uuid,
                    MasterRole.name == "workspace_user",
                    WorkspaceRole.is_system_role == True
                )
                result = await db.execute(stmt)
                workspace_role_to_assign = result.scalars().first()
                
                if not workspace_role_to_assign:
                    raise HTTPException(
                        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                        detail="Default workspace_user role not found for workspace"
                    )
        else:
            # Create new workspace
            new_workspace = Workspace(
                name=request.workspace_name,
                slug=request.workspace_slug,
                status=WorkspaceStatus.active,
                db_type=DBType.postgresql,
                db_config={"encrypted": encrypt_credentials({})},
                schema_metadata={"tables": {}},
                schema_version=0
            )
            db.add(new_workspace)
            await db.flush()
            workspace_to_use = new_workspace
            
            # Create workspace roles
            stmt = select(MasterRole)
            result = await db.execute(stmt)
            all_master_roles = result.scalars().all()
            
            # Determine target role
            target_master_role_name = "consumer_admin"  # default
            
            # If user selected 'Run My Organization', they should get workspace_admin role
            # This could be indicated by a specific flag in the request or by the frontend
            # passing the appropriate role_id for workspace_admin
            # Check if there's a desired role specified in the request
            if request.desired_role and request.desired_role in ['platform_admin', 'consumer_admin', 'workspace_admin', 'workspace_user']:
                target_master_role_name = request.desired_role
            elif request.role_id:
                # Find master role for provided workspace role
                try:
                    # Validate that role_id is a proper UUID
                    if not isinstance(request.role_id, str) or len(request.role_id) != 36:
                        logger.warning(f"Invalid role_id format for new workspace: {request.role_id}")
                    else:
                        role_uuid = uuid.UUID(request.role_id)
                        stmt = select(WorkspaceRole).where(WorkspaceRole.id == role_uuid)
                        result = await db.execute(stmt)
                        provided_role = result.scalars().first()
                        if provided_role:
                            stmt = select(MasterRole).where(MasterRole.id == provided_role.master_role_id)
                            result = await db.execute(stmt)
                            master_role = result.scalars().first()
                            if master_role:
                                target_master_role_name = master_role.name
                except (ValueError, Exception) as e:
                    logger.warning(f"Failed to lookup role for new workspace: {e}")
                    # Continue with default role
            
            # Create all workspace roles
            new_ws_roles_by_name: dict[str, WorkspaceRole] = {}
            for master_role in all_master_roles:
                workspace_role = WorkspaceRole(
                    workspace_id=new_workspace.id,
                    master_role_id=master_role.id,
                    is_system_role=True
                )
                db.add(workspace_role)
                await db.flush()
                new_ws_roles_by_name[master_role.name] = workspace_role

                # Keep reference to target role
                if master_role.name == target_master_role_name:
                    workspace_role_to_assign = workspace_role

            if not workspace_role_to_assign:
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail=f"System error: {target_master_role_name} master role not found"
                )

            # Seed permission mappings for all new workspace roles
            await _seed_permission_mappings(db, new_ws_roles_by_name)
        
        # Get the master role name for the assigned workspace role
        stmt = select(MasterRole).where(MasterRole.id == workspace_role_to_assign.master_role_id)
        result = await db.execute(stmt)
        assigned_master_role = result.scalars().first()
        
        if not assigned_master_role:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to get master role for workspace role"
            )
        
        assigned_role_name = assigned_master_role.name
        
        # Create user
        new_user = User(
            workspace_id=workspace_to_use.id,
            keycloak_id=kc_user_uuid,
            email=request.email,
            workspace_role_id=workspace_role_to_assign.id,
            auth_role_id=workspace_role_to_assign.master_role_id,
            auth_role=UserRole(assigned_role_name),
            is_active=True
        )
        db.add(new_user)
        await db.commit()
        await db.refresh(workspace_to_use)
        await db.refresh(new_user)
        
        # Setup menu mappings for new workspace
        if not request.workspace_id:
            try:
                from backend.scripts.setup_menu_system import _setup_new_workspace_roles
                from sqlalchemy import create_engine
                from sqlalchemy.orm import sessionmaker
                
                sync_engine = create_engine(settings.database_url, echo=False)
                SyncSession = sessionmaker(bind=sync_engine)
                sync_session = SyncSession()
                
                try:
                    _setup_new_workspace_roles(sync_session, workspace_to_use.id)
                    logger.info(f"Menu mappings set up for new workspace: {workspace_to_use.slug}")
                finally:
                    sync_session.close()
                    sync_engine.dispose()
            except Exception as menu_err:
                logger.error(f"Failed to set up menu mappings for workspace {workspace_to_use.slug}: {menu_err}")
        
        logger.info(f"Signup complete for {request.email} in {workspace_to_use.slug} with role {assigned_role_name}")
        
        # Send verification email
        try:
            from backend.services.administration.email_service import email_service
            email_sent = await email_service.send_verification_email(request.email)
            if email_sent:
                logger.info(f"Verification email sent to {request.email}")
            else:
                logger.warning(f"Failed to send verification email to {request.email}")
        except Exception as email_err:
            logger.error(f"Email service error: {email_err}")
        
        return SignupResponse(
            user_id=str(new_user.id),
            workspace_id=str(workspace_to_use.id),
            role_assigned=assigned_role_name,
            message="Account created successfully. Please check your email to verify your account."
        )
        
    except Exception as db_err:
        await db.rollback()
        logger.error(f"Signup database error: {db_err}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to complete signup. Please contact support."
        )