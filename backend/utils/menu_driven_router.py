"""
Menu-Driven Router Integration
Integrates dynamic routing with the database-driven menu system
"""
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Dict, Any
import logging

from backend.database import get_db
from backend.models.db_class import MenuItem
from backend.utils.dynamic_routing import dynamic_router, register_api_route
from backend.middleware.auth import get_current_user, require_role

logger = logging.getLogger(__name__)

class MenuDrivenRouter:
    """
    Router that dynamically registers endpoints based on menu item configurations
    stored in the database.
    """
    
    def __init__(self):
        self.is_initialized = False
    
    async def initialize_from_database(self, db: AsyncSession):
        """
        Initialize router by reading menu items from database.
        """
        if self.is_initialized:
            logger.info("Menu-driven router already initialized")
            return
        
        try:
            # Get all active menu items with URL patterns
            stmt = select(MenuItem).where(
                MenuItem.is_menu_item == True,
                MenuItem.is_active == True,
                MenuItem.url_pattern.isnot(None),
                MenuItem.url_pattern.notin_(["/", "#"])
            )
            result = await db.execute(stmt)
            menu_items = result.scalars().all()
            
            logger.info(f"Found {len(menu_items)} menu items with URL patterns")
            
            # Register routes for each menu item
            for item in menu_items:
                self._register_menu_item_route(item)
            
            self.is_initialized = True
            logger.info("Menu-driven router initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize menu-driven router: {e}")
            raise
    
    def _register_menu_item_route(self, menu_item: MenuItem):
        """
        Register a single menu item as an API route.
        """
        # Create handler function for this menu item
        async def menu_item_handler(
            current_user = Depends(get_current_user),
            db: AsyncSession = Depends(get_db)
        ):
            # This would typically fetch the actual data for this menu item
            # For now, return placeholder data
            return {
                "menu_item": menu_item.name,
                "display_name": menu_item.display_name,
                "url_pattern": menu_item.url_pattern,
                "route": menu_item.route,
                "message": f"Handler for {menu_item.display_name} not fully implemented",
                "user": str(current_user.user_id) if current_user else None
            }
        
        # Extract tags from menu category
        tags = [menu_item.category.display_name] if menu_item.category else ["Menu Items"]
        
        # Register the route
        register_api_route(
            url_pattern=menu_item.url_pattern,
            handler=menu_item_handler,
            methods=["GET"],
            tags=tags,
            summary=f"Endpoint for {menu_item.display_name}"
        )
        
        logger.info(f"Registered route for menu item: {menu_item.display_name} -> {menu_item.url_pattern}")

# Global instance
menu_driven_router = MenuDrivenRouter()

# Integration function
async def setup_menu_driven_routing(app: FastAPI, db: AsyncSession):
    """
    Set up menu-driven routing for the application.
    
    Args:
        app: FastAPI application instance
        db: Database session
    """
    try:
        # Initialize the menu-driven router
        await menu_driven_router.initialize_from_database(db)
        
        # Mount all dynamic routes
        registered_count = dynamic_router.register_all_routes(app)
        
        logger.info(f"Menu-driven routing setup complete. Registered {registered_count} routes.")
        return registered_count
        
    except Exception as e:
        logger.error(f"Failed to setup menu-driven routing: {e}")
        raise

# Example usage in main.py:
"""
# In your main.py, replace hardcoded router registration with:

# Remove hardcoded routes like:
# app.include_router(onboarding.router, prefix="/api/v1/onboarding", tags=["Onboarding"])

# Add dynamic menu-driven routing:
@app.on_event("startup")
async def setup_dynamic_routing():
    async with AsyncSessionLocal() as db:
        await setup_menu_driven_routing(app, db)
"""