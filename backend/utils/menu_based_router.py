"""
Dynamic Route Registration Based on Menu Analysis
Implements the exact URL patterns and hierarchical structure from your menu data
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
import logging

from backend.database import get_db
from backend.middleware.auth import get_current_user
from backend.services.administration.permission_service import permission_service

logger = logging.getLogger(__name__)

# Generated from menu analysis - these are your actual URL patterns
DEVELOPER_ROUTES = {
    # Category route
    "/api/v1/developer": {
        "name": "view_developer",
        "display_name": "Developer",
        "permissions": ["view_developer"],
        "methods": ["GET"],
        "handler": "developer_category_handler"
    },
    
    # Menu item routes
    "/api/v1/developer/db_config": {
        "name": "view_db_config", 
        "display_name": "DB Config",
        "permissions": ["view_developer", "view_db_config"],
        "methods": ["GET"],
        "handler": "db_config_handler"
    },
    
    "/api/v1/developer/db_schema": {
        "name": "view_db_schema",
        "display_name": "DB Schema", 
        "permissions": ["view_developer", "view_db_schema"],
        "methods": ["GET"],
        "handler": "db_schema_handler"
    },
    
    "/api/v1/developer/api_key": {
        "name": "view_api_key",
        "display_name": "API Key",
        "permissions": ["view_developer", "view_api_key"], 
        "methods": ["GET"],
        "handler": "api_key_handler"
    }
}

# Future expansion templates (as you mentioned)
FUTURE_ROUTE_TEMPLATES = {
    "db_config": {
        "base_url": "/api/v1/developer/db_config",
        "actions": ["create", "edit", "delete", "view"],
        "permissions": ["view_developer", "view_db_config", "db_config_{action}"]
    },
    "db_schema": {
        "base_url": "/api/v1/developer/db_schema", 
        "actions": ["create", "edit", "delete", "view"],
        "permissions": ["view_developer", "view_db_schema", "db_schema_{action}"]
    },
    "api_key": {
        "base_url": "/api/v1/developer/api_key",
        "actions": ["create", "edit", "delete", "view"], 
        "permissions": ["view_developer", "view_api_key", "api_key_{action}"]
    }
}

class MenuBasedRouter:
    """
    Router that dynamically registers routes based on actual menu URL patterns
    """
    
    def __init__(self):
        self.registered_routes = {}
    
    def create_handler(self, route_config: dict):
        """
        Create a handler function for a specific route
        """
        async def handler(
            current_user = Depends(get_current_user),
            db: AsyncSession = Depends(get_db)
        ):
            # Check permissions
            required_permissions = route_config["permissions"]
            user_permissions = await get_permissions_for_user(db, current_user.user_id)
            
            # Check if user has any of the required permissions or has wildcard access
            has_permission = (
                "*" in user_permissions or 
                any(perm in user_permissions for perm in required_permissions)
            )
            
            if not has_permission:
                raise HTTPException(
                    status_code=403,
                    detail=f"Insufficient permissions. Required: {required_permissions}"
                )
            
            # Return route data (in real implementation, fetch actual data)
            return {
                "route": route_config["name"],
                "display_name": route_config["display_name"],
                "url_pattern": list(self.registered_routes.keys())[0] if self.registered_routes else "unknown",
                "required_permissions": required_permissions,
                "user_permissions": list(user_permissions),
                "user_id": str(current_user.user_id),
                "message": f"Access granted to {route_config['display_name']}"
            }
        
        return handler
    
    def register_menu_routes(self, app) -> int:
        """
        Register all menu-based routes with the FastAPI application
        
        Returns:
            Number of routes registered
        """
        registered_count = 0
        
        # Register developer category and item routes
        for url_pattern, config in DEVELOPER_ROUTES.items():
            try:
                # Create router for this specific URL pattern
                router = APIRouter()
                
                # Create and register handler
                handler = self.create_handler(config)
                router.add_api_route(
                    path="",  # Empty path since we're mounting at the URL pattern
                    endpoint=handler,
                    methods=config["methods"],
                    tags=["Developer"],
                    summary=f"Endpoint for {config['display_name']}"
                )
                
                # Mount the router at the specific URL pattern
                app.include_router(router, prefix=url_pattern)
                
                self.registered_routes[url_pattern] = config
                registered_count += 1
                
                logger.info(f"✅ Registered route: {url_pattern} -> {config['display_name']}")
                
            except Exception as e:
                logger.error(f"❌ Failed to register route {url_pattern}: {e}")
        
        logger.info(f"Successfully registered {registered_count} menu-based routes")
        return registered_count
    
    def generate_future_routes(self, app, item_name: str) -> List[str]:
        """
        Generate and register future expansion routes for a menu item
        
        Args:
            app: FastAPI application
            item_name: Name of the menu item (e.g., "db_config")
            
        Returns:
            List of registered route URLs
        """
        if item_name not in FUTURE_ROUTE_TEMPLATES:
            logger.warning(f"No template found for item: {item_name}")
            return []
        
        template = FUTURE_ROUTE_TEMPLATES[item_name]
        registered_routes = []
        
        for action in template["actions"]:
            # Generate URL pattern
            url_pattern = f"{template['base_url']}/{action}"
            
            # Generate permission name
            permission_name = template["permissions"][-1].format(action=action)
            
            # Create route configuration
            route_config = {
                "name": f"{item_name}_{action}",
                "display_name": f"{item_name.replace('_', ' ').title()} {action.title()}",
                "permissions": template["permissions"][:-1] + [permission_name],
                "methods": ["POST"] if action in ["create", "edit", "delete"] else ["GET"],
                "handler": f"{item_name}_{action}_handler"
            }
            
            try:
                # Create and register the route
                router = APIRouter()
                handler = self.create_handler(route_config)
                
                router.add_api_route(
                    path="",
                    endpoint=handler,
                    methods=route_config["methods"],
                    tags=["Developer", item_name.replace('_', ' ').title()],
                    summary=f"Endpoint for {route_config['display_name']}"
                )
                
                app.include_router(router, prefix=url_pattern)
                self.registered_routes[url_pattern] = route_config
                registered_routes.append(url_pattern)
                
                logger.info(f"✅ Registered future route: {url_pattern}")
                
            except Exception as e:
                logger.error(f"❌ Failed to register future route {url_pattern}: {e}")
        
        return registered_routes

# Global instance
menu_router = MenuBasedRouter()

# Integration function for main.py
def setup_menu_based_routing(app) -> int:
    """
    Set up menu-based routing in main.py
    
    Usage in main.py:
    ```
    @app.on_event("startup")
    async def setup_routing():
        registered = setup_menu_based_routing(app)
        logger.info(f"Menu-based routing: {registered} routes registered")
    ```
    """
    return menu_router.register_menu_routes(app)

# Example of how to add future routes dynamically
def add_future_routes_for_item(app, item_name: str) -> List[str]:
    """
    Add future expansion routes for a specific menu item
    
    Usage:
    ```
    # When you want to add CRUD operations for db_config
    new_routes = add_future_routes_for_item(app, "db_config")
    logger.info(f"Added routes: {new_routes}")
    ```
    """
    return menu_router.generate_future_routes(app, item_name)
