"""
Menu service to handle role-based menu access control.
"""

from typing import List, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from backend.models import (
    MenuItem, 
    MenuCategory, 
    RoleMenuItemMapping, 
    WorkspaceRole,
    User
)


class MenuService:
    """
    Service class to handle menu-related operations with role-based access control.
    """
    
    @staticmethod
    async def get_user_menu_items(
        db: AsyncSession,
        user_id: str
    ) -> List[Dict[str, Any]]:
        """
        Get menu items accessible to a specific user based on their workspace role.
        
        Args:
            db: Database session
            user_id: ID of the user
            
        Returns:
            List of menu items accessible to the user
        """
        # Get the user to determine their workspace role
        user_result = await db.execute(
            select(User)
            .where(User.keycloak_id == user_id)
        )
        user = user_result.scalars().first()
        
        if not user or not user.workspace_role_id:
            return []
        
        # Get menu items for the user's workspace role
        return await MenuService._get_menu_items_for_workspace_role(
            db, 
            str(user.workspace_role_id)
        )
    
    @staticmethod
    async def _get_menu_items_for_workspace_role(
        db: AsyncSession,
        workspace_role_id: str
    ) -> List[Dict[str, Any]]:
        """
        Get menu items for a specific workspace role.
        
        Args:
            db: Database session
            workspace_role_id: ID of the workspace role
            
        Returns:
            List of menu items accessible to the role
        """
        from sqlalchemy.orm import joinedload
        
        result = await db.execute(
            select(MenuItem)
            .options(joinedload(MenuItem.category))
            .join(MenuCategory)
            .join(RoleMenuItemMapping)
            .where(
                RoleMenuItemMapping.workspace_role_id == workspace_role_id,
                RoleMenuItemMapping.is_visible == True,
                MenuItem.is_active == True
            )
            .order_by(MenuCategory.sort_order, MenuItem.sort_order)
        )
        
        menu_items = result.unique().scalars().all()
        
        # Build result list with category information
        result_items = []
        for item in menu_items:
            result_items.append({
                'id': str(item.id),
                'name': item.name,
                'display_name': item.display_name,
                'url_pattern': item.url_pattern,
                'route': item.route,
                'icon': item.icon,
                'sort_order': item.sort_order,
                'is_enabled': True,
                'category_name': item.category.name if item.category else '',
                'category_display_name': item.category.display_name if item.category else '',
                'category_icon': item.category.icon if item.category else '',
                'category_sort_order': item.category.sort_order if item.category else 999
            })
        
        return result_items
    
    @staticmethod
    async def get_menu_items_by_role_name(
        db: AsyncSession,
        role_name: str  # This is the master role name (platform_admin, etc.)
    ) -> List[Dict[str, Any]]:
        """
        Get menu items accessible to a specific role name.
        
        Args:
            db: Database session
            role_name: Name of the role (platform_admin, consumer_admin, etc.)
            
        Returns:
            List of menu items accessible to the role
        """
        # First get the workspace role that corresponds to this master role
        result = await db.execute(
            select(WorkspaceRole)
            .join(WorkspaceRole.master_role)
            .where(WorkspaceRole.master_role.has(name=role_name))
            .limit(1)  # Get any workspace role with this master role
        )
        workspace_role = result.scalars().first()
        
        if not workspace_role:
            return []
        
        return await MenuService._get_menu_items_for_workspace_role(
            db,
            str(workspace_role.id)
        )
    
    @staticmethod
    async def check_menu_access(
        db: AsyncSession,
        user_id: str,
        menu_item_name: str
    ) -> bool:
        """
        Check if a user has access to a specific menu item.
        
        Args:
            db: Database session
            user_id: ID of the user
            menu_item_name: Name of the menu item to check
            
        Returns:
            True if the user has access, False otherwise
        """
        # Get the user to determine their workspace role
        user_result = await db.execute(
            select(User)
            .where(User.keycloak_id == user_id)
        )
        user = user_result.scalars().first()
        
        if not user or not user.workspace_role_id:
            return False
        
        # Check if the menu item is mapped to the user's workspace role
        result = await db.execute(
            select(RoleMenuItemMapping)
            .join(MenuItem)
            .where(
                RoleMenuItemMapping.workspace_role_id == user.workspace_role_id,
                MenuItem.name == menu_item_name,
                RoleMenuItemMapping.is_visible == True
            )
        )
        
        mapping = result.scalars().first()
        return mapping is not None
    
    @staticmethod
    async def get_user_menu_structure(
        db: AsyncSession,
        user_id: str
    ) -> Dict[str, Any]:
        """
        Get the complete menu structure for a user organized by categories.
        
        Args:
            db: Database session
            user_id: ID of the user
            
        Returns:
            Dictionary containing menu structure organized by categories
        """
        # Get the user to determine their workspace role
        user_result = await db.execute(
            select(User)
            .where(User.keycloak_id == user_id)
        )
        user = user_result.scalars().first()
        
        if not user or not user.workspace_role_id:
            return {'categories': [], 'items': []}
        
        from sqlalchemy.orm import joinedload
        
        # Get menu items for the user's workspace role
        result = await db.execute(
            select(MenuItem)
            .options(joinedload(MenuItem.category))
            .join(RoleMenuItemMapping)
            .where(
                RoleMenuItemMapping.workspace_role_id == user.workspace_role_id,
                RoleMenuItemMapping.is_visible == True,
                MenuItem.is_active == True
            )
            .order_by(MenuItem.sort_order)
        )
        
        menu_items = result.unique().scalars().all()
        
        # Organize items by category
        categories_map = {}
        items_list = []
        
        for item in menu_items:
            # Add category if not already present
            category_id = str(item.category.id) if item.category else ''
            if category_id not in categories_map:
                categories_map[category_id] = {
                    'id': category_id,
                    'name': item.category.name if item.category else 'uncategorized',
                    'display_name': item.category.display_name if item.category else 'Uncategorized',
                    'icon': item.category.icon if item.category else '',
                    'sort_order': item.category.sort_order if item.category else 999
                }
            
            # Add item to list
            items_list.append({
                'id': str(item.id),
                'name': item.name,
                'display_name': item.display_name,
                'url_pattern': item.url_pattern,
                'route': item.route,
                'icon': item.icon,
                'sort_order': item.sort_order,
                'category_id': category_id,
                'is_enabled': True
            })
        
        # Sort categories by sort order
        categories_list = sorted(categories_map.values(), 
                               key=lambda x: x['sort_order'])
        
        return {
            'categories': categories_list,
            'items': items_list
        }


# Role-based access control constants
MENU_ACCESS_PERMISSIONS = {
    # Platform Admin - B2B App Owner
    "platform_admin": {
        # Dashboard - All roles
        "dashboard",
        
        # Studio - All roles
        "agents",
        "templates",
        
        # Developer - Platform Admin + Consumer Admin only
        "view_db_config",
        "view_db_schema",
        "view_api_key",
        
        # Administration - Varies by role
        "view_consumers",      # Platform Admin only
        "view_workspaces",     # Platform Admin + Consumer Admin
        "view_users",          # Platform Admin + Consumer Admin + Workspace Admin
        "view_roles",          # Platform Admin + Consumer Admin
        
        # Profile - All roles (except theme for some)
        "view_profile",   # All roles
        "theme"           # Platform Admin + Consumer Admin
    },
    
    # Consumer Admin - SaaS Owner (Integrates B2B App)
    "consumer_admin": {
        # Dashboard - All roles
        "dashboard",
        
        # Studio - All roles
        "agents",
        "templates",
        
        # Developer - Platform Admin + Consumer Admin only
        "view_db_config",
        "view_db_schema",
        "view_api_key",
        
        # Administration - Varies by role
        "view_workspaces",     # Platform Admin + Consumer Admin
        "view_users",          # Platform Admin + Consumer Admin + Workspace Admin
        "view_roles",          # Platform Admin + Consumer Admin
        
        # Profile - All roles (except theme for some)
        "view_profile",   # All roles
        "theme"           # Platform Admin + Consumer Admin
    },
    
    # Workspace Admin - Tenant (Uses SaaS)
    "workspace_admin": {
        # Dashboard - All roles
        "dashboard",
        
        # Studio - All roles
        "agents",
        "templates",

        # Administration - Varies by role
        "view_workspaces",     # Platform Admin + Consumer Admin
        "view_users",          # Platform Admin + Consumer Admin + Workspace Admin
        "view_roles",          # Platform Admin + Consumer Admin + Workspace Admin
        
        # Profile - All roles
        "view_profile",   # All roles
    },
    
    # Workspace User - Tenant's Employee
    "workspace_user": {
        # Dashboard - All roles
        "dashboard",
        
        # Studio - All roles
        "agents",
        "templates",
        
        # Profile - All roles
        "view_profile",   # All roles
    }
}