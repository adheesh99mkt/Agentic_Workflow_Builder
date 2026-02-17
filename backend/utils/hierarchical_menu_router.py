"""
Hierarchical Menu-Driven Router
Handles complex nested URL patterns and dynamic menu structures
Supports parent-child relationships and hierarchical permissions
"""
from fastapi import FastAPI, Depends, HTTPException, Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Dict, Any, Optional
import logging
import uuid

from backend.database import get_db
from backend.models.db_class import MenuItem, MenuCategory
from backend.utils.dynamic_routing import dynamic_router, register_api_route
from backend.middleware.auth import get_current_user, require_role
from backend.services.administration.permission_service import permission_service

logger = logging.getLogger(__name__)

class HierarchicalMenuRouter:
    """
    Advanced router that handles hierarchical menu structures and nested URL patterns.
    Supports dynamic route registration based on parent-child menu relationships.
    """
    
    def __init__(self):
        self.is_initialized = False
        self.route_handlers: Dict[str, callable] = {}
    
    async def initialize_hierarchical_routing(self, db: AsyncSession):
        """
        Initialize router by reading hierarchical menu structure from database.
        """
        if self.is_initialized:
            logger.info("Hierarchical router already initialized")
            return
        
        try:
            # Get all menu categories first
            stmt = select(MenuCategory).where(
                MenuCategory.is_active == True
            ).order_by(MenuCategory.sort_order)
            result = await db.execute(stmt)
            categories = result.scalars().all()
            
            logger.info(f"Found {len(categories)} active menu categories")
            
            # For each category, get its menu items and register routes
            for category in categories:
                await self._register_category_routes(db, category)
            
            self.is_initialized = True
            logger.info("Hierarchical menu router initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize hierarchical router: {e}")
            raise
    
    async def _register_category_routes(self, db: AsyncSession, category: MenuCategory):
        """
        Register all routes for a menu category and its nested items.
        """
        # Get top-level menu items for this category
        stmt = select(MenuItem).where(
            MenuItem.category_id == category.id,
            MenuItem.is_menu_item == True,
            MenuItem.is_active == True,
            MenuItem.parent_id.is_(None)  # Top-level items
        ).order_by(MenuItem.sort_order)
        
        result = await db.execute(stmt)
        top_level_items = result.scalars().all()
        
        logger.info(f"Category '{category.display_name}' has {len(top_level_items)} top-level items")
        
        # Register routes for each top-level item and its children
        for item in top_level_items:
            await self._register_menu_item_hierarchy(db, item, category)
    
    async def _register_menu_item_hierarchy(self, db: AsyncSession, menu_item: MenuItem, category: MenuCategory):
        """
        Recursively register a menu item and all its children.
        """
        # Register the main item route
        if menu_item.url_pattern and menu_item.url_pattern not in ["/", "#"]:
            await self._register_single_route(db, menu_item, category)
        
        # Get and register child items
        stmt = select(MenuItem).where(
            MenuItem.parent_id == menu_item.id,
            MenuItem.is_menu_item == True,
            MenuItem.is_active == True
        ).order_by(MenuItem.sort_order)
        
        result = await db.execute(stmt)
        child_items = result.scalars().all()
        
        for child in child_items:
            await self._register_menu_item_hierarchy(db, child, category)
    
    async def _register_single_route(self, db: AsyncSession, menu_item: MenuItem, category: MenuCategory):
        """
        Register a single menu item as an API route with proper permission handling.
        """
        # Create handler function for this menu item
        async def menu_item_handler(
            request: Request,
            current_user = Depends(get_current_user),
            db: AsyncSession = Depends(get_db)
        ):
            try:
                # Get user permissions
                user_permissions = await permission_service.get_permissions_for_user(db, current_user.user_id)
                
                # Check if user has permission for this menu item
                required_permission = menu_item.name  # Using menu item name as permission code
                has_permission = "*" in user_permissions or required_permission in user_permissions
                
                if not has_permission:
                    raise HTTPException(
                        status_code=403,
                        detail=f"Insufficient permissions for {menu_item.display_name}"
                    )
                
                # Return menu item data (in real implementation, this would fetch actual data)
                return {
                    "menu_item": {
                        "id": str(menu_item.id),
                        "name": menu_item.name,
                        "display_name": menu_item.display_name,
                        "url_pattern": menu_item.url_pattern,
                        "route": menu_item.route,
                        "category": category.display_name,
                        "parent_id": str(menu_item.parent_id) if menu_item.parent_id else None
                    },
                    "user": {
                        "id": str(current_user.user_id),
                        "permissions": list(user_permissions)
                    },
                    "message": f"Access granted to {menu_item.display_name}",
                    "request_path": request.url.path
                }
                
            except HTTPException:
                raise
            except Exception as e:
                logger.error(f"Error in menu item handler {menu_item.name}: {e}")
                raise HTTPException(
                    status_code=500,
                    detail="Internal server error"
                )
        
        # Extract tags from menu category and item
        tags = [category.display_name]
        if menu_item.parent_id:
            # Add parent item name to tags for better organization
            parent_stmt = select(MenuItem).where(MenuItem.id == menu_item.parent_id)
            parent_result = await db.execute(parent_stmt)
            parent = parent_result.scalar_one_or_none()
            if parent:
                tags.append(parent.display_name)
        
        # Register the route
        register_api_route(
            url_pattern=menu_item.url_pattern,
            handler=menu_item_handler,
            methods=["GET"],
            tags=tags,
            summary=f"Endpoint for {menu_item.display_name}"
        )
        
        logger.info(f"Registered hierarchical route: {menu_item.display_name} -> {menu_item.url_pattern}")

# Global instance
hierarchical_menu_router = HierarchicalMenuRouter()

# Integration function
async def setup_hierarchical_menu_routing(app: FastAPI, db: AsyncSession):
    """
    Set up hierarchical menu-driven routing for the application.
    
    Args:
        app: FastAPI application instance
        db: Database session
    """
    try:
        # Initialize the hierarchical menu router
        await hierarchical_menu_router.initialize_hierarchical_routing(db)
        
        # Mount all dynamic routes
        registered_count = dynamic_router.register_all_routes(app)
        
        logger.info(f"Hierarchical menu routing setup complete. Registered {registered_count} routes.")
        return registered_count
        
    except Exception as e:
        logger.error(f"Failed to setup hierarchical menu routing: {e}")
        raise

# URL Pattern Analysis Utility
def analyze_menu_url_patterns(menu_data: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Analyze menu structure to understand URL pattern hierarchy and permissions.
    
    Args:
        menu_data: Menu data from /user/me/menu endpoint
        
    Returns:
        Analysis of URL patterns, hierarchy, and permission structure
    """
    analysis = {
        "total_categories": 0,
        "total_items": 0,
        "hierarchical_patterns": [],
        "permission_mapping": {},
        "url_structure": {}
    }
    
    def analyze_category(category_data: Dict[str, Any], parent_path: str = ""):
        analysis["total_categories"] += 1
        category_name = category_data.get("name", "unknown")
        category_url = category_data.get("url_pattern", "")
        
        # Store category URL structure
        if category_url:
            analysis["url_structure"][category_url] = {
                "type": "category",
                "name": category_name,
                "display_name": category_data.get("display_name", ""),
                "children": []
            }
        
        # Analyze children items
        children = category_data.get("children", [])
        for child in children:
            analyze_item(child, category_url, [category_name])
            analysis["total_items"] += 1
    
    def analyze_item(item_data: Dict[str, Any], parent_url: str, permission_path: List[str]):
        item_name = item_data.get("name", "unknown")
        item_url = item_data.get("url_pattern", "")
        item_permissions = permission_path + [item_name]
        
        # Store item URL structure
        if item_url:
            analysis["url_structure"][item_url] = {
                "type": "item",
                "name": item_name,
                "display_name": item_data.get("display_name", ""),
                "parent_url": parent_url,
                "permissions": item_permissions
            }
            
            # Store hierarchical pattern
            analysis["hierarchical_patterns"].append({
                "url": item_url,
                "parent_url": parent_url,
                "full_permission_path": " -> ".join(item_permissions),
                "depth": len(item_permissions)
            })
            
            # Store permission mapping
            analysis["permission_mapping"][item_name] = {
                "url_pattern": item_url,
                "required_permissions": item_permissions,
                "display_name": item_data.get("display_name", "")
            }
        
        # Recursively analyze children
        children = item_data.get("children", [])
        for child in children:
            analyze_item(child, item_url, item_permissions)
            analysis["total_items"] += 1
    
    # Analyze each category in the menu data
    for category in menu_data:
        analyze_category(category)
    
    return analysis

# Example usage:
"""
# In your main.py startup event:

@app.on_event("startup")
async def setup_hierarchical_routing():
    async with AsyncSessionLocal() as db:
        # Get menu data for analysis (optional)
        menu_data = await get_user_menu_data()  # Your existing menu service
        analysis = analyze_menu_url_patterns(menu_data)
        logger.info(f"Menu Analysis: {analysis}")
        
        # Setup hierarchical routing
        await setup_hierarchical_menu_routing(app, db)
"""
