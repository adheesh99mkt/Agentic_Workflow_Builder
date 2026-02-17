"""
Service to handle custom role creation, management, and propagation functionality.
Implements custom role workspace ownership conditions and downward propagation features.
"""

from typing import List, Optional, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_
from sqlalchemy.orm import joinedload
import uuid
from datetime import datetime

from backend.models import (
    WorkspaceRole, 
    MasterRole, 
    User, 
    Workspace,
    MasterPermissionMenu,
    RolePermissionMenuMapping
)
from backend.services.administration.permission_service import permission_service


class CustomRoleService:
    """
    Service class for handling custom role operations with workspace ownership rules
    and downward propagation features.
    """
    
    @staticmethod
    async def can_create_workspace(
        db: AsyncSession,
        user_id: str
    ) -> bool:
        """
        Check if a user can create an independent workspace based on role hierarchy.
        
        Rules:
        - platform_admin, consumer_admin: Can create independent workspaces
        - workspace_admin: Can create independent workspaces if custom role has >= workspace_admin access
        - workspace_user: Cannot create independent workspaces
        - custom roles: Can create independent workspaces if they have >= workspace_admin level access
        
        Args:
            db: Database session
            user_id: User ID to check
            
        Returns:
            True if user can create independent workspace, False otherwise
        """
        # Get user's workspace role and master role
        user_result = await db.execute(
            select(User)
            .options(joinedload(User.workspace_role).joinedload(WorkspaceRole.master_role))
            .where(User.keycloak_id == user_id)
        )
        user = user_result.scalars().first()
        
        if not user or not user.workspace_role:
            return False
            
        workspace_role = user.workspace_role
        master_role = workspace_role.master_role
        
        # If it's a system role (not custom)
        if workspace_role.is_system_role:
            # Only platform_admin and consumer_admin can create independent workspaces
            if master_role.name in ["platform_admin", "consumer_admin"]:
                return True
            # workspace_admin can create if they meet access criteria (would need custom role check)
            elif master_role.name == "workspace_admin":
                # For system workspace_admin, they can create independent workspaces
                return True
            else:
                # workspace_user cannot create independent workspaces
                return False
        else:
            # For custom roles, check if they have workspace_admin level access or higher
            # This would involve checking permissions to see if they have admin-level access
            return await CustomRoleService._has_workspace_admin_level_access(
                db, 
                workspace_role.id
            )
    
    @staticmethod
    async def _has_workspace_admin_level_access(
        db: AsyncSession,
        workspace_role_id: uuid.UUID
    ) -> bool:
        """
        Check if a custom role has workspace_admin level access or higher.
        
        Args:
            db: Database session
            workspace_role_id: ID of the workspace role to check
            
        Returns:
            True if the role has admin-level access, False otherwise
        """
        # Get permissions for this workspace role
        perms_result = await db.execute(
            select(MasterPermissionMenu)
            .join(RolePermissionMenuMapping)
            .where(RolePermissionMenuMapping.workspace_role_id == workspace_role_id)
        )
        permissions = perms_result.scalars().all()
        
        # Check for critical admin permissions that would indicate admin-level access
        admin_permissions = {
            'manage_workspaces', 'manage_users', 'manage_consumers',
            'manage_db_config', 'manage_api_key', 'manage_templates',
            'create_agent', 'update_agent', 'delete_agent'
        }
        
        permission_names = {perm.name for perm in permissions}
        
        # If the role has any admin-level permissions, consider it admin-capable
        return bool(admin_permissions.intersection(permission_names))
    
    @staticmethod
    async def get_child_workspaces_for_spreading(
        db: AsyncSession,
        parent_workspace_id: uuid.UUID
    ) -> List[Dict[str, Any]]:
        """
        Get child workspaces under a parent workspace for downward propagation.
        
        Args:
            db: Database session
            parent_workspace_id: ID of the parent workspace
            
        Returns:
            List of child workspaces with selection metadata
        """
        # In the current architecture, child workspaces would be workspaces 
        # that are somehow linked to the parent workspace (this would depend on
        # how workspace hierarchies are implemented in your system)
        
        # For now, assuming a flat workspace structure with possible connections
        # through user relationships or other linking mechanisms
        
        # Get workspaces that could be considered "children" of the parent
        # This would depend on your specific business logic for workspace relationships
        result = await db.execute(
            select(Workspace)
            .where(Workspace.id != parent_workspace_id)  # Exclude parent
            .order_by(Workspace.name)
        )
        workspaces = result.scalars().all()
        
        # Convert to response format with selection metadata
        workspace_list = []
        for ws in workspaces:
            workspace_list.append({
                'id': str(ws.id),
                'name': ws.name,
                'slug': ws.slug,
                'status': ws.status.value if hasattr(ws.status, 'value') else ws.status,
                'is_selected': False  # Default to not selected
            })
            
        return workspace_list
    
    @staticmethod
    async def propagate_custom_role_downward(
        db: AsyncSession,
        custom_role_id: uuid.UUID,
        target_workspace_ids: List[str],
        current_user_id: str
    ) -> Dict[str, Any]:
        """
        Propagate a custom role to selected child workspaces.
        
        Args:
            db: Database session
            custom_role_id: ID of the custom role to propagate
            target_workspace_ids: List of workspace IDs to propagate to
            current_user_id: ID of the user initiating the propagation
            
        Returns:
            Result dictionary with success/failure information
        """
        try:
            # Get the original custom role
            original_role_result = await db.execute(
                select(WorkspaceRole)
                .where(WorkspaceRole.id == custom_role_id)
                .options(joinedload(WorkspaceRole.master_role))
            )
            original_role = original_role_result.scalars().first()
            
            if not original_role or original_role.is_system_role:
                return {
                    'success': False,
                    'message': 'Original role not found or is not a custom role'
                }
                
            # Get the original role's permissions
            original_perms_result = await db.execute(
                select(MasterPermissionMenu)
                .join(RolePermissionMenuMapping)
                .where(RolePermissionMenuMapping.workspace_role_id == custom_role_id)
            )
            original_permissions = original_perms_result.scalars().all()
            
            propagated_count = 0
            errors = []
            
            for workspace_id_str in target_workspace_ids:
                try:
                    workspace_id = uuid.UUID(workspace_id_str)
                    
                    # Check if user has permission to create roles in target workspace
                    # (This would need to be validated based on user's role in target workspace)
                    
                    # Create a new custom role in the target workspace with same properties
                    new_custom_role = WorkspaceRole(
                        workspace_id=workspace_id,
                        master_role_id=original_role.master_role_id,  # Base role
                        custom_role_name=original_role.custom_role_name,
                        custom_role_description=original_role.custom_role_description,
                        is_system_role=False,
                        created_by_user_id=None  # Would need to map the current user in target workspace
                    )
                    db.add(new_custom_role)
                    await db.flush()  # Get the ID
                    
                    # Copy permissions from original role to new role
                    for perm in original_permissions:
                        mapping = RolePermissionMenuMapping(
                            workspace_role_id=new_custom_role.id,
                            permission_id=perm.id
                        )
                        db.add(mapping)
                    
                    await permission_service.invalidate_permission_cache(new_custom_role.id)
                    propagated_count += 1
                    
                except Exception as e:
                    errors.append(f"Failed to propagate to workspace {workspace_id_str}: {str(e)}")
            
            await db.commit()
            
            return {
                'success': True,
                'propagated_count': propagated_count,
                'errors': errors,
                'message': f'Successfully propagated custom role to {propagated_count} workspaces'
            }
            
        except Exception as e:
            await db.rollback()
            return {
                'success': False,
                'message': f'Error propagating custom role: {str(e)}'
            }
    
    @staticmethod
    async def validate_workspace_creation_rights(
        db: AsyncSession,
        user_id: str,
        role_id: Optional[uuid.UUID] = None
    ) -> Dict[str, Any]:
        """
        Validate if a user has rights to create a workspace with specific role requirements.
        
        Args:
            db: Database session
            user_id: User ID to validate
            role_id: Optional role ID to check against
            
        Returns:
            Validation result with allowed/disallowed reasons
        """
        # Get user's current role and workspace
        user_result = await db.execute(
            select(User)
            .options(joinedload(User.workspace_role).joinedload(WorkspaceRole.master_role))
            .where(User.keycloak_id == user_id)
        )
        user = user_result.scalars().first()
        
        if not user or not user.workspace_role:
            return {
                'can_create': False,
                'reason': 'User not found or has no workspace role',
                'allowed_roles': []
            }
        
        user_workspace_role = user.workspace_role
        user_master_role = user_workspace_role.master_role
        
        # Determine what roles this user can assign/create based on hierarchy
        allowed_roles = []
        
        if user_master_role.name == "platform_admin":
            # Platform admin can create any role type in new workspace
            master_roles_result = await db.execute(
                select(MasterRole).order_by(MasterRole.hierarchy_level)
            )
            all_roles = master_roles_result.scalars().all()
            allowed_roles = [role.name for role in all_roles]
            
        elif user_master_role.name == "consumer_admin":
            # Consumer admin can create consumer_admin, workspace_admin, workspace_user roles
            master_roles_result = await db.execute(
                select(MasterRole)
                .where(MasterRole.hierarchy_level >= user_master_role.hierarchy_level)
                .order_by(MasterRole.hierarchy_level)
            )
            allowed_roles = [role.name for role in master_roles_result.scalars().all()]
            
        elif user_master_role.name == "workspace_admin":
            # Workspace admin can create workspace_admin, workspace_user roles
            master_roles_result = await db.execute(
                select(MasterRole)
                .where(or_(
                    MasterRole.hierarchy_level > user_master_role.hierarchy_level,  # Lower level roles
                    and_(
                        MasterRole.hierarchy_level == user_master_role.hierarchy_level,
                        MasterRole.name == "workspace_admin"  # Same level but self-role
                    )
                ))
                .order_by(MasterRole.hierarchy_level)
            )
            allowed_roles = [role.name for role in master_roles_result.scalars().all()]
        else:
            # workspace_user cannot create workspaces
            return {
                'can_create': False,
                'reason': 'Workspace users cannot create independent workspaces',
                'allowed_roles': []
            }
        
        return {
            'can_create': True,
            'reason': 'User has workspace creation rights',
            'allowed_roles': allowed_roles
        }


# Export the service
custom_role_service = CustomRoleService()
