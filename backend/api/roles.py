from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Optional
from pydantic import BaseModel
import uuid

from database import get_db, set_tenant_context
from models import User, MasterRole, MasterPermissionMenu, RolePermissionMenuMapping, WorkspaceRole
from middleware.auth import get_current_user, require_any_role, TokenData, get_visible_roles, get_user_menu_items, get_user_permissions
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

class RoleCreate(BaseModel):
    name: str
    description: Optional[str] = None
    permissions: List[str]

class RoleUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    permissions: Optional[List[str]] = None

class RoleResponse(BaseModel):
    id: uuid.UUID
    name: str
    description: Optional[str]
    permissions: List[str]
    
    class Config:
        from_attributes = True

@router.get("/", response_model=List[RoleResponse])
async def list_roles(
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """
    List custom workspace roles for current tenant.
    Returns only custom roles (is_system_role = False) from workspace_roles table.
    """
    if not current_user.tenant_id:
        raise HTTPException(status_code=400, detail="Tenant context required")

    await set_tenant_context(db, current_user.tenant_id)

    tenant_id = uuid.UUID(current_user.tenant_id) if isinstance(current_user.tenant_id, str) else current_user.tenant_id

    # Fetch custom workspace_roles (not system roles)
    result = await db.execute(
        select(WorkspaceRole)
        .where(
            WorkspaceRole.tenant_id == tenant_id,
            WorkspaceRole.is_system_role == False  # Only custom roles
        )
    )
    custom_roles = result.scalars().all()

    # Build response with permission list for each custom role
    response = []
    for role in custom_roles:
        # Get permission names for this workspace_role
        perms_result = await db.execute(
            select(MasterPermissionMenu.name)
            .join(RolePermissionMenuMapping)
            .where(RolePermissionMenuMapping.workspace_role_id == role.id)
        )
        permission_names = [row[0] for row in perms_result.fetchall()]

        response.append(RoleResponse(
            id=role.id,
            name=role.custom_role_name or "Unnamed Role",
            description=role.custom_role_description,
            permissions=permission_names
        ))

    return response

@router.post("/", response_model=RoleResponse)
async def create_role(
    role_in: RoleCreate,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(require_any_role(["platform_admin", "consumer_admin", "tenant_admin"]))
):
    """
    Create a simple custom role (legacy endpoint - use /custom for full features).
    Creates a custom workspace_role with tenant_user base role.
    """
    if not current_user.tenant_id:
        raise HTTPException(status_code=400, detail="Tenant context required")

    await set_tenant_context(db, current_user.tenant_id)
    tenant_id = uuid.UUID(current_user.tenant_id) if isinstance(current_user.tenant_id, str) else current_user.tenant_id

    # Get current user for created_by
    user_result = await db.execute(
        select(User).where(User.keycloak_id == current_user.user_id)
    )
    current_db_user = user_result.scalar_one_or_none()

    # Get tenant_user master_role as base (default for simple role creation)
    master_role_result = await db.execute(
        select(MasterRole).where(MasterRole.name == "tenant_user")
    )
    base_master_role = master_role_result.scalar_one_or_none()

    if not base_master_role:
        raise HTTPException(status_code=500, detail="Base master role not found")

    # Create custom workspace_role
    new_workspace_role = WorkspaceRole(
        tenant_id=tenant_id,
        master_role_id=base_master_role.id,
        custom_role_name=role_in.name,
        custom_role_description=role_in.description,
        is_system_role=False,
        created_by_user_id=current_db_user.id if current_db_user else None
    )
    db.add(new_workspace_role)
    await db.flush()

    # Map permission names to permission IDs
    if role_in.permissions:
        perms_result = await db.execute(
            select(MasterPermissionMenu)
            .where(MasterPermissionMenu.name.in_(role_in.permissions))
        )
        permissions = perms_result.scalars().all()

        for perm in permissions:
            mapping = RolePermissionMenuMapping(
                workspace_role_id=new_workspace_role.id,
                permission_id=perm.id
            )
            db.add(mapping)

    await db.commit()
    await db.refresh(new_workspace_role)

    return RoleResponse(
        id=new_workspace_role.id,
        name=new_workspace_role.custom_role_name,
        description=new_workspace_role.custom_role_description,
        permissions=role_in.permissions
    )

@router.patch("/{role_id}", response_model=RoleResponse)
async def update_role(
    role_id: uuid.UUID,
    role_in: RoleUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(require_any_role(["platform_admin", "consumer_admin", "tenant_admin"]))
):
    """
    Update a custom workspace role.
    Updates name, description, and/or permissions.
    """
    if not current_user.tenant_id:
        raise HTTPException(status_code=400, detail="Tenant context required")

    await set_tenant_context(db, current_user.tenant_id)
    tenant_id = uuid.UUID(current_user.tenant_id) if isinstance(current_user.tenant_id, str) else current_user.tenant_id

    # Fetch custom workspace_role
    result = await db.execute(
        select(WorkspaceRole).where(
            WorkspaceRole.id == role_id,
            WorkspaceRole.tenant_id == tenant_id,
            WorkspaceRole.is_system_role == False  # Only allow updating custom roles
        )
    )
    workspace_role = result.scalar_one_or_none()

    if not workspace_role:
        raise HTTPException(status_code=404, detail="Custom role not found")

    # Update name and description
    if role_in.name is not None:
        workspace_role.custom_role_name = role_in.name
    if role_in.description is not None:
        workspace_role.custom_role_description = role_in.description

    # Update permissions if provided
    if role_in.permissions is not None:
        # Delete existing permission mappings
        await db.execute(
            select(RolePermissionMenuMapping).where(
                RolePermissionMenuMapping.workspace_role_id == workspace_role.id
            )
        )
        await db.execute(
            RolePermissionMenuMapping.__table__.delete().where(
                RolePermissionMenuMapping.workspace_role_id == workspace_role.id
            )
        )

        # Add new permission mappings
        if role_in.permissions:
            perms_result = await db.execute(
                select(MasterPermissionMenu)
                .where(MasterPermissionMenu.name.in_(role_in.permissions))
            )
            permissions = perms_result.scalars().all()

            for perm in permissions:
                mapping = RolePermissionMenuMapping(
                    workspace_role_id=workspace_role.id,
                    permission_id=perm.id
                )
                db.add(mapping)

    await db.commit()
    await db.refresh(workspace_role)

    # Get updated permission names
    perms_result = await db.execute(
        select(MasterPermissionMenu.name)
        .join(RolePermissionMenuMapping)
        .where(RolePermissionMenuMapping.workspace_role_id == workspace_role.id)
    )
    permission_names = [row[0] for row in perms_result.fetchall()]

    return RoleResponse(
        id=workspace_role.id,
        name=workspace_role.custom_role_name,
        description=workspace_role.custom_role_description,
        permissions=permission_names
    )

@router.delete("/{role_id}")
async def delete_role(
    role_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(require_any_role(["platform_admin", "consumer_admin", "tenant_admin"]))
):
    """
    Delete a custom workspace role.
    Only custom roles (is_system_role = False) can be deleted.
    """
    if not current_user.tenant_id:
        raise HTTPException(status_code=400, detail="Tenant context required")

    await set_tenant_context(db, current_user.tenant_id)
    tenant_id = uuid.UUID(current_user.tenant_id) if isinstance(current_user.tenant_id, str) else current_user.tenant_id

    # Fetch custom workspace_role
    result = await db.execute(
        select(WorkspaceRole).where(
            WorkspaceRole.id == role_id,
            WorkspaceRole.tenant_id == tenant_id,
            WorkspaceRole.is_system_role == False  # Only allow deleting custom roles
        )
    )
    workspace_role = result.scalar_one_or_none()

    if not workspace_role:
        raise HTTPException(status_code=404, detail="Custom role not found")

    # Check if any users are assigned this role
    users_with_role = await db.execute(
        select(User).where(User.workspace_role_id == workspace_role.id)
    )
    if users_with_role.scalar_one_or_none():
        raise HTTPException(
            status_code=400,
            detail="Cannot delete role: users are still assigned to this role"
        )

    # Delete permission mappings first
    await db.execute(
        RolePermissionMenuMapping.__table__.delete().where(
            RolePermissionMenuMapping.workspace_role_id == workspace_role.id
        )
    )

    # Delete the workspace_role
    await db.delete(workspace_role)
    await db.commit()

    return {"status": "success"}


# ============================================================
# WORKSPACE ROLES (For User Assignment)
# ============================================================

class WorkspaceRoleResponse(BaseModel):
    """Response model for workspace roles available for user assignment"""
    id: str
    name: str  # Display name (custom_role_name or master_role display_name)
    description: Optional[str]
    is_system_role: bool
    master_role_name: Optional[str]  # e.g., "consumer_admin", "tenant_admin"

    class Config:
        from_attributes = True

@router.get("/workspace", response_model=List[WorkspaceRoleResponse])
async def list_workspace_roles(
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """
    List workspace roles visible to current user based on hierarchy.

    Hierarchy rules:
    - platform_admin (level 1): sees all roles
    - consumer_admin (level 2): sees consumer_admin, tenant_admin, tenant_user + custom roles
    - tenant_admin (level 3): sees tenant_admin, tenant_user + custom roles
    - tenant_user (level 4): sees only tenant_user + custom roles

    Returns:
    - System workspace_roles (filtered by hierarchy)
    - Custom workspace_roles (all from same tenant)
    """
    if not current_user.tenant_id:
        raise HTTPException(status_code=400, detail="Tenant context required")

    await set_tenant_context(db, current_user.tenant_id)
    tenant_id = uuid.UUID(current_user.tenant_id) if isinstance(current_user.tenant_id, str) else current_user.tenant_id

    # Get current user's role hierarchy level
    from models import User
    user_result = await db.execute(
        select(User, MasterRole)
        .join(MasterRole, User.role_id == MasterRole.id)
        .where(User.keycloak_id == current_user.user_id)
    )
    user_data = user_result.first()

    if not user_data:
        raise HTTPException(status_code=404, detail="User not found")

    current_user_obj, current_user_master_role = user_data
    user_hierarchy_level = current_user_master_role.hierarchy_level

    # Fetch workspace_roles with hierarchy filtering
    # System roles: only show if hierarchy_level >= user's level (lower privilege roles)
    # Custom roles: show all from same tenant
    result = await db.execute(
        select(WorkspaceRole, MasterRole)
        .outerjoin(MasterRole, WorkspaceRole.master_role_id == MasterRole.id)
        .where(
            (WorkspaceRole.tenant_id == tenant_id) &
            (
                # System roles: hierarchy check (only equal or lower privilege)
                (
                    (WorkspaceRole.is_system_role == True) &
                    (MasterRole.hierarchy_level >= user_hierarchy_level)
                ) |
                # Custom roles: always visible in same tenant
                (WorkspaceRole.is_system_role == False)
            )
        )
        .order_by(WorkspaceRole.is_system_role.desc(), MasterRole.hierarchy_level)
    )
    workspace_roles = result.all()

    response = []
    for workspace_role, master_role in workspace_roles:
        # Determine display name and description
        if workspace_role.is_system_role and master_role:
            # System role - use master_role display info
            name = master_role.display_name
            description = master_role.description
            master_role_name = master_role.name
        else:
            # Custom role - use custom_role info
            name = workspace_role.custom_role_name or "Unnamed Role"
            description = workspace_role.custom_role_description
            master_role_name = master_role.name if master_role else None

        response.append(WorkspaceRoleResponse(
            id=str(workspace_role.id),
            name=name,
            description=description,
            is_system_role=workspace_role.is_system_role,
            master_role_name=master_role_name
        ))

    return response


# ============================================================
# MASTER ROLES & PERMISSIONS (UUID-Based System)
# ============================================================

class MasterRoleResponse(BaseModel):
    id: str
    name: str
    display_name: str
    description: Optional[str]
    is_system_role: bool
    hierarchy_level: int

    class Config:
        from_attributes = True


class PermissionResponse(BaseModel):
    id: str
    name: str
    display_name: str
    description: Optional[str]
    menu_category: Optional[str]
    url_pattern: str
    http_method: str
    is_menu_item: bool
    icon: Optional[str]
    sort_order: int

    class Config:
        from_attributes = True


class MenuItemResponse(BaseModel):
    name: str
    display_name: str
    url: str
    icon: Optional[str]
    category: Optional[str]
    sort_order: int


@router.get("/master-roles", response_model=List[MasterRoleResponse])
async def list_master_roles(
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """
    List all master roles visible to the current user.

    Visibility rules:
    - platform_admin: sees all roles
    - consumer_admin: sees consumer_admin, tenant_admin, tenant_user + custom roles in their tenant
    - tenant_admin: sees tenant_admin, tenant_user + custom roles in their tenant
    - tenant_user: sees only tenant_user
    """
    try:
        visible_roles = await get_visible_roles(db, current_user.user_id)

        return [
            MasterRoleResponse(
                id=role["id"],
                name=role["name"],
                display_name=role["display_name"],
                description=role["description"],
                is_system_role=role["is_system_role"],
                hierarchy_level=role["hierarchy_level"]
            )
            for role in visible_roles
        ]

    except Exception as e:
        logger.error(f"Error fetching master roles: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch master roles: {str(e)}"
        )


@router.get("/permissions", response_model=List[PermissionResponse])
async def list_all_permissions(
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """
    List all available permissions in the system.

    This endpoint is useful for:
    - Admins creating custom roles
    - Understanding available permissions
    """
    try:
        # Only admins can see all permissions
        if not any(role in ["platform_admin", "consumer_admin", "tenant_admin"] for role in current_user.roles):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions"
            )

        stmt = select(MasterPermissionMenu).order_by(MasterPermissionMenu.sort_order)
        result = await db.execute(stmt)
        permissions = result.scalars().all()

        return [
            PermissionResponse(
                id=str(perm.id),
                name=perm.name,
                display_name=perm.display_name,
                description=perm.description,
                menu_category=perm.menu_category,
                url_pattern=perm.url_pattern,
                http_method=perm.http_method,
                is_menu_item=perm.is_menu_item,
                icon=perm.icon,
                sort_order=perm.sort_order
            )
            for perm in permissions
        ]

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching permissions: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch permissions: {str(e)}"
        )


@router.get("/permissions/me", response_model=List[str])
async def get_my_permissions(
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """
    Get current user's permissions as a list of permission names.

    Returns:
    - ["*"] for platform_admin (all permissions)
    - List of permission names for other roles
    """
    try:
        permissions = await get_user_permissions(db, current_user.user_id)
        return permissions

    except Exception as e:
        logger.error(f"Error fetching user permissions: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch permissions: {str(e)}"
        )


@router.get("/permissions/role/{role_id}", response_model=List[PermissionResponse])
async def get_role_permissions(
    role_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """Get all permissions for a specific role"""
    try:
        # Check if role is visible to user
        visible_roles = await get_visible_roles(db, current_user.user_id)
        visible_role_ids = [role["id"] for role in visible_roles]

        if str(role_id) not in visible_role_ids:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Role not found"
            )

        # Fetch role permissions
        stmt = (
            select(MasterPermissionMenu)
            .join(RolePermissionMenuMapping)
            .where(RolePermissionMenuMapping.role_id == role_id)
            .order_by(MasterPermissionMenu.sort_order)
        )
        result = await db.execute(stmt)
        permissions = result.scalars().all()

        return [
            PermissionResponse(
                id=str(perm.id),
                name=perm.name,
                display_name=perm.display_name,
                description=perm.description,
                menu_category=perm.menu_category,
                url_pattern=perm.url_pattern,
                http_method=perm.http_method,
                is_menu_item=perm.is_menu_item,
                icon=perm.icon,
                sort_order=perm.sort_order
            )
            for perm in permissions
        ]

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching role permissions: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch role permissions: {str(e)}"
        )


@router.get("/menu", response_model=List[MenuItemResponse])
async def get_user_menu(
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """
    Get navigation menu items for current user based on their permissions.

    Returns only menu items (is_menu_item = TRUE) that the user has access to.
    """
    try:
        menu_items = await get_user_menu_items(db, current_user.user_id)

        return [
            MenuItemResponse(
                name=item["name"],
                display_name=item["display_name"],
                url=item["url"],
                icon=item["icon"],
                category=item["category"],
                sort_order=item["sort_order"]
            )
            for item in menu_items
        ]

    except Exception as e:
        logger.error(f"Error fetching user menu: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch user menu: {str(e)}"
        )


# ============================================================
# CUSTOM ROLE CREATION (Workspace-Scoped, UUID-Based)
# ============================================================

class CustomRoleCreateRequest(BaseModel):
    name: str
    description: Optional[str] = None
    base_role_id: uuid.UUID  # UUID of master_role (tenant_admin or tenant_user)
    permission_ids: List[uuid.UUID]  # UUIDs from master_permission_menu


class CustomRoleResponse(BaseModel):
    id: str
    name: str
    description: Optional[str]
    base_role_name: str
    permission_count: int
    tenant_id: str
    created_at: str


@router.post("/custom", response_model=CustomRoleResponse)
async def create_custom_role(
    request: CustomRoleCreateRequest,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """
    Create a custom role in the current user's workspace (tenant).

    Rules (Hierarchical Range Control):
    - tenant_admin: Can only choose base_role_id = tenant_admin OR tenant_user
    - consumer_admin: Can choose base_role_id = consumer_admin, tenant_admin, OR tenant_user
    - platform_admin: Can choose any base_role_id

    IMPORTANT: Uses UUIDs for permission_ids (best practice)

    Request:
    {
      "name": "Sales Manager",
      "description": "Manages sales team",
      "base_role_id": "uuid-of-tenant-user",
      "permission_ids": ["uuid1", "uuid2", "uuid3"]
    }
    """
    try:
        # STEP 1: Validate tenant context
        if not current_user.tenant_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Tenant context required"
            )

        tenant_id = uuid.UUID(current_user.tenant_id)

        # STEP 2: Get current user's master_role for permission validation
        stmt = select(User).where(User.keycloak_id == current_user.user_id)
        result = await db.execute(stmt)
        current_db_user = result.scalars().first()

        if not current_db_user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )

        # Get user's workspace_role
        stmt = select(WorkspaceRole).where(WorkspaceRole.id == current_db_user.workspace_role_id)
        result = await db.execute(stmt)
        user_workspace_role = result.scalars().first()

        if not user_workspace_role or not user_workspace_role.master_role_id:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Could not determine user's role"
            )

        # Get user's master_role
        stmt = select(MasterRole).where(MasterRole.id == user_workspace_role.master_role_id)
        result = await db.execute(stmt)
        user_master_role = result.scalars().first()

        if not user_master_role:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Could not determine user's role"
            )

        # STEP 3: Get base_role (the role this custom role is based on)
        stmt = select(MasterRole).where(MasterRole.id == request.base_role_id)
        result = await db.execute(stmt)
        base_master_role = result.scalars().first()

        if not base_master_role:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid base_role_id"
            )

        # STEP 4: Validate hierarchical range control
        if user_master_role.name == "tenant_user":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Tenant users cannot create custom roles"
            )
        elif user_master_role.name == "tenant_admin":
            # Can only choose tenant_admin or tenant_user
            if base_master_role.name not in ["tenant_admin", "tenant_user"]:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Tenant admins can only create roles based on tenant_admin or tenant_user"
                )
        elif user_master_role.name == "consumer_admin":
            # Can only choose consumer_admin, tenant_admin, or tenant_user
            if base_master_role.name not in ["consumer_admin", "tenant_admin", "tenant_user"]:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Consumer admins cannot create platform_admin based roles"
                )
        # platform_admin can choose any base_role_id

        # STEP 5: Validate permission_ids exist
        stmt = select(MasterPermissionMenu).where(
            MasterPermissionMenu.id.in_(request.permission_ids)
        )
        result = await db.execute(stmt)
        permissions = result.scalars().all()

        if len(permissions) != len(request.permission_ids):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Some permission_ids are invalid"
            )

        # STEP 6: Check if custom role name already exists in this tenant
        stmt = select(WorkspaceRole).where(
            WorkspaceRole.tenant_id == tenant_id,
            WorkspaceRole.custom_role_name == request.name
        )
        result = await db.execute(stmt)
        existing_role = result.scalars().first()

        if existing_role:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Custom role '{request.name}' already exists in this workspace"
            )

        # STEP 7: Create custom workspace_role
        custom_workspace_role = WorkspaceRole(
            tenant_id=tenant_id,
            master_role_id=request.base_role_id,  # Base role
            custom_role_name=request.name,
            custom_role_description=request.description,
            is_system_role=False,
            created_by_user_id=current_db_user.id
        )
        db.add(custom_workspace_role)
        await db.flush()

        logger.info(f"Created custom role '{request.name}' in tenant {tenant_id}")

        # STEP 8: Copy base role permissions
        base_workspace_role_stmt = select(WorkspaceRole).where(
            WorkspaceRole.tenant_id == tenant_id,
            WorkspaceRole.master_role_id == request.base_role_id,
            WorkspaceRole.is_system_role == True
        )
        result = await db.execute(base_workspace_role_stmt)
        base_workspace_role = result.scalars().first()

        if base_workspace_role:
            # Copy base permissions
            base_perms_stmt = select(RolePermissionMenuMapping.permission_id).where(
                RolePermissionMenuMapping.workspace_role_id == base_workspace_role.id
            )
            result = await db.execute(base_perms_stmt)
            base_permission_ids = [row[0] for row in result.fetchall()]

            for perm_id in base_permission_ids:
                mapping = RolePermissionMenuMapping(
                    workspace_role_id=custom_workspace_role.id,
                    permission_id=perm_id
                )
                db.add(mapping)

            logger.info(f"Copied {len(base_permission_ids)} base permissions")

        # STEP 9: Add additional permissions (using UUIDs)
        for perm_id in request.permission_ids:
            # Check if permission already exists (from base role)
            existing_mapping = await db.execute(
                select(RolePermissionMenuMapping).where(
                    RolePermissionMenuMapping.workspace_role_id == custom_workspace_role.id,
                    RolePermissionMenuMapping.permission_id == perm_id
                )
            )
            if not existing_mapping.scalars().first():
                mapping = RolePermissionMenuMapping(
                    workspace_role_id=custom_workspace_role.id,
                    permission_id=perm_id
                )
                db.add(mapping)

        await db.commit()
        await db.refresh(custom_workspace_role)

        # STEP 10: Count total permissions
        total_perms = await db.execute(
            select(RolePermissionMenuMapping).where(
                RolePermissionMenuMapping.workspace_role_id == custom_workspace_role.id
            )
        )
        permission_count = len(total_perms.scalars().all())

        logger.info(f"Custom role '{request.name}' created successfully with {permission_count} total permissions")

        return CustomRoleResponse(
            id=str(custom_workspace_role.id),
            name=custom_workspace_role.custom_role_name,
            description=custom_workspace_role.custom_role_description,
            base_role_name=base_master_role.name,
            permission_count=permission_count,
            tenant_id=str(tenant_id),
            created_at=custom_workspace_role.created_at.isoformat()
        )

    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        logger.error(f"Error creating custom role: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create custom role: {str(e)}"
        )
