"""
Dynamic Router Registration System
Automatically registers API routes based on menu item configurations
Eliminates hardcoded router prefixes and enables menu-driven routing
"""
from fastapi import APIRouter, FastAPI
from typing import Dict, List, Callable, Any
import logging

logger = logging.getLogger(__name__)

class DynamicRouter:
    """
    Manages dynamic route registration based on menu configurations.
    Reads route patterns from menu items and automatically registers endpoints.
    """
    
    def __init__(self):
        self.route_registry: Dict[str, Dict[str, Any]] = {}
        self.registered_routes: List[str] = []
    
    def register_route(
        self, 
        url_pattern: str, 
        handler: Callable,
        methods: List[str] = ["GET"],
        tags: List[str] = None,
        summary: str = None
    ):
        """
        Register a route pattern with its handler function.
        
        Args:
            url_pattern: The URL pattern (e.g., "/api/v1/agents")
            handler: The function to handle requests to this route
            methods: HTTP methods allowed (GET, POST, PUT, DELETE, etc.)
            tags: OpenAPI tags for documentation
            summary: Route summary for documentation
        """
        if url_pattern in self.route_registry:
            logger.warning(f"Route {url_pattern} already registered, overwriting...")
        
        self.route_registry[url_pattern] = {
            "handler": handler,
            "methods": methods,
            "tags": tags or [],
            "summary": summary,
            "registered": False
        }
        
        logger.info(f"Registered route: {url_pattern} [{', '.join(methods)}]")
    
    def register_routes_from_menu(self, menu_items: List[Dict[str, Any]]):
        """
        Automatically register routes based on menu item configurations.
        
        Args:
            menu_items: List of menu item dictionaries with url_pattern keys
        """
        for item in menu_items:
            url_pattern = item.get("url_pattern")
            route = item.get("route")
            
            if url_pattern and url_pattern not in ["/", "#"]:
                # Create a placeholder handler for now
                def create_handler(route_name: str):
                    async def handler():
                        return {"message": f"Route handler for {route_name} not implemented yet"}
                    return handler
                
                handler = create_handler(route or url_pattern)
                
                # Extract tags from the URL pattern
                tags = self._extract_tags_from_url(url_pattern)
                
                self.register_route(
                    url_pattern=url_pattern,
                    handler=handler,
                    methods=["GET"],
                    tags=tags,
                    summary=f"Endpoint for {item.get('display_name', route)}"
                )
    
    def _extract_tags_from_url(self, url_pattern: str) -> List[str]:
        """
        Extract meaningful tags from URL pattern for API documentation.
        """
        # Remove API version prefix
        clean_path = url_pattern.replace("/api/v1/", "/").strip("/")
        
        # Extract main resource name
        parts = clean_path.split("/")
        if parts:
            main_resource = parts[0].replace("_", " ").title()
            return [main_resource]
        return ["API"]
    
    def register_all_routes(self, app: FastAPI):
        """
        Register all stored routes with the FastAPI application.
        
        Args:
            app: FastAPI application instance
        """
        registered_count = 0
        
        for url_pattern, route_info in self.route_registry.items():
            if not route_info["registered"]:
                router = APIRouter()
                
                # Register the route with the router
                router.add_api_route(
                    path="",
                    endpoint=route_info["handler"],
                    methods=route_info["methods"],
                    tags=route_info["tags"],
                    summary=route_info["summary"]
                )
                
                # Mount the router at the URL pattern
                app.include_router(router, prefix=url_pattern)
                
                route_info["registered"] = True
                self.registered_routes.append(url_pattern)
                registered_count += 1
                
                logger.info(f"Mounted router for: {url_pattern}")
        
        logger.info(f"Successfully registered {registered_count} dynamic routes")
        return registered_count

# Global instance
dynamic_router = DynamicRouter()

# Convenience functions for route registration
def register_api_route(
    url_pattern: str, 
    handler: Callable,
    methods: List[str] = ["GET"],
    tags: List[str] = None,
    summary: str = None
):
    """
    Convenience function to register API routes.
    """
    dynamic_router.register_route(
        url_pattern=url_pattern,
        handler=handler,
        methods=methods,
        tags=tags,
        summary=summary
    )

def register_menu_routes(menu_items: List[Dict[str, Any]]):
    """
    Convenience function to register routes from menu items.
    """
    dynamic_router.register_routes_from_menu(menu_items)

def mount_dynamic_routes(app: FastAPI):
    """
    Mount all registered dynamic routes to the FastAPI application.
    """
    return dynamic_router.register_all_routes(app)