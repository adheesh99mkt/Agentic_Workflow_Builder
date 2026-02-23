"""
Settings API Routers

This module provides FastAPI routers for application settings and configuration
management. The settings module enables administrators and users to configure
application behavior, manage preferences, and control system-wide settings.

Core Modules:
- settings: Application configuration and settings management endpoints

System Architecture:
- Settings APIs provide comprehensive configuration management functionality
- Support for application-level and user-level settings with proper scoping
- Configuration validation and persistence with error handling
- Settings retrieval and update endpoints with access control
- Audit trail for configuration changes and version management

Usage Example:
    from backend.api.settings import router as settings_router
    app.include_router(settings_router, prefix="/api/v1/settings", tags=["settings"])

The settings module enables:
- Centralized application configuration management
- User-specific preference settings and customization
- System-wide configuration updates with proper validation
- Configuration versioning and rollback capabilities
- Secure access control for administrative settings
"""

from fastapi import APIRouter

# Import individual routers
from backend.api.settings.settings import settings_router
from backend.api.settings.theme import theme_router


# Create main settings router
settings_router = APIRouter()


# Include all sub-routers
# No sub-routers to include for settings module

__all__ = ['settings_router', 'themes_router']
