"""
Utilities Package

This package contains utility functions, helper classes, and common tools
used across the application. Utilities provide reusable functionality that
simplifies development and maintains consistency throughout the codebase.

Essential Components:
- db_helpers.py: Database utility functions for common operations and session management
- dynamic_routing.py: Dynamic route registration and API endpoint management
- hierarchical_menu_router.py: Hierarchical menu-based routing system
- menu_based_router.py: Menu-driven routing implementation for navigation
- menu_driven_router.py: Advanced menu-driven routing with database integration

Design Principles:
- Utilities provide reusable functionality without business logic
- Database helpers abstract common SQLAlchemy operations
- Routing utilities enable flexible navigation and API structure
- Response helpers ensure consistent API response formatting
- Validation utilities provide common data validation patterns
- Clean separation between utility functions and core business logic

Usage Examples:
    from backend.utils import get_decrypted_db_config, setup_menu_driven_routing, setup_hierarchical_menu_routing, setup_menu_based_routing
         
    # Database operations
    config = get_decrypted_db_config(encrypted_config)
        
    # Dynamic routing setup
    await setup_menu_driven_routing(app, db)
    await setup_hierarchical_menu_routing(app, db)
    await setup_menu_based_routing(app)

The utilities package enables:
- Consistent database access patterns across modules
- Standardized error handling and response formatting
- Reusable validation and data processing functions
- Flexible routing configuration and management
- Reduced code duplication through shared utilities
"""

# Import core utility functions for easy access
from backend.utils.db_helpers import get_decrypted_db_config
from backend.utils.dynamic_routing import register_api_route
from backend.utils.menu_driven_router import setup_menu_driven_routing
from backend.utils.hierarchical_menu_router import setup_hierarchical_menu_routing, analyze_menu_url_patterns
from backend.utils.menu_based_router import setup_menu_based_routing

__all__ = [
    'get_decrypted_db_config',
    'register_api_route',
    'setup_menu_driven_routing',
    'setup_hierarchical_menu_routing',
    'analyze_menu_url_patterns',
    'setup_menu_based_routing'
]