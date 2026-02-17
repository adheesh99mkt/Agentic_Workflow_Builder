"""
Role-based menu access control service.
Defines permissions for each role in the platform based on workspace roles.
"""

from typing import Dict, List, Set
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from backend.models import WorkspaceRole, MenuItem, RoleMenuItemMapping


class MenuAccessControlService:
    """
    Service to manage role-based menu access permissions based on workspace roles.
    
    Role Hierarchy:
    - platform_admin (B2B App Owner) - Highest level
    - consumer_admin (SaaS Owner) - Integrates B2B app
    - workspace_admin (Tenant) - Uses SaaS
    - workspace_user (Tenant's Employee) - Lowest level
    
    Access Rules:
    1. Dashboard - All roles have access
    2. Agents - All roles have access (My Agents + Create Agents tabs)
    3. Library/Templates - All roles have access
    4. Developer Menu - Only platform_admin and consumer_admin
    5. Administration Menu:
       - Consumers: Only platform_admin
       - Workspaces: platform_admin + consumer_admin
       - Users: platform_admin + consumer_admin + workspace_admin
    6. Profile Menu:
       - View Profile: All roles
       - Theme: Only platform_admin + consumer_admin
    """
    
    @staticmethod
    async def get_menu_items_for_workspace_role(
        db: AsyncSession, 
        workspace_role_id: str
    ) -> List[dict]:
        """
        Get all menu items that are visible to a specific workspace role.
        
        Args:
            db: Database session
            workspace_role_id: ID of the workspace role
            
        Returns:
            List of menu items accessible to the role
        """
        # Get menu items mapped to this workspace role
        result = await db.execute(
            select(MenuItem)
            .join(RoleMenuItemMapping)
            .where(
                RoleMenuItemMapping.workspace_role_id == workspace_role_id,
                RoleMenuItemMapping.is_visible == True,
                MenuItem.is_active == True
            )
            .order_by(MenuItem.sort_order)
        )
        
        menu_items = result.scalars().all()
        
        # Convert to dictionary format
        menu_items_dict = []
        for item in menu_items:
            menu_items_dict.append({
                "id": str(item.id),
                "name": item.name,
                "display_name": item.display_name,
                "url_pattern": item.url_pattern,
                "route": item.route,
                "icon": item.icon,
                "sort_order": item.sort_order,
                "category_id": str(item.category_id),
                "category_name": item.category.name,
                "category_display_name": item.category.display_name,
                "is_enabled": True  # Assuming all visible items are enabled
            })
        
        return menu_items_dict
    
    @staticmethod
    async def get_menu_items_for_user(
        db: AsyncSession, 
        user_id: str
    ) -> List[dict]:
        """
        Get all menu items accessible to a specific user based on their workspace role.
        
        Args:
            db: Database session
            user_id: ID of the user
            
        Returns:
            List of menu items accessible to the user
        """
        # First get the user's workspace role
        from models import User
        
        user_result = await db.execute(
            select(User).where(User.id == user_id)
        )
        user = user_result.scalars().first()
        
        if not user or not user.workspace_role_id:
            return []
        
        # Get menu items for the user's workspace role
        return await MenuAccessControlService.get_menu_items_for_workspace_role(
            db, 
            str(user.workspace_role_id)
        )
    
    @staticmethod
    async def has_menu_access(
        db: AsyncSession,
        workspace_role_id: str,
        menu_item_name: str
    ) -> bool:
        """
        Check if a workspace role has access to a specific menu item.
        
        Args:
            db: Database session
            workspace_role_id: ID of the workspace role
            menu_item_name: Name of the menu item to check
            
        Returns:
            True if the role has access, False otherwise
        """
        result = await db.execute(
            select(RoleMenuItemMapping)
            .join(MenuItem)
            .where(
                RoleMenuItemMapping.workspace_role_id == workspace_role_id,
                MenuItem.name == menu_item_name,
                RoleMenuItemMapping.is_visible == True
            )
        )
        
        mapping = result.scalars().first()
        return mapping is not None


# Global instance
menu_access_control_service = MenuAccessControlService()