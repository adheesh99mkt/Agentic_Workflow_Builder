"""
Developer API Routers

This module provides FastAPI routers for developer functionality including
schema management, validation, and webhook handling. The developer module
enables developers to configure, validate, and integrate their applications
with the platform's data and workflow systems.

Core Modules:
- schema: Schema definition, management, and CRUD operations for data structures
- schema_intelligence: Schema analysis, optimization, and intelligence services
- validation: Schema and data validation endpoints with comprehensive error reporting
- webhooks: Webhook configuration, management, and event delivery systems

System Architecture:
- Developer APIs provide essential tools for schema management and validation
- Integration with schema intelligence services for automated analysis
- Webhook support for real-time external system integration
- Developer-focused endpoints for system configuration and debugging
- Comprehensive validation and error reporting capabilities

Usage Example:
    from backend.api.developer import router as developer_router
    app.include_router(developer_router, prefix="/api/v1/developer", tags=["developer"])

The developer module enables:
- Schema-first development approach with comprehensive management tools
- Automated schema validation and quality assurance
- Real-time integration with external systems via webhooks
- Intelligent schema analysis and optimization recommendations
- Developer productivity through standardized APIs and tools
"""

from fastapi import APIRouter

# Import individual routers
from backend.api.developer.schema import schema_router
from backend.api.developer.schema_intelligence import schema_intelligence_router
from backend.api.developer.validation import validation_router
from backend.api.developer.webhooks import webhooks_router

# Create main developer router
developer_router = APIRouter(prefix="/developer", tags=["developer"])

# Include all sub-routers
developer_router.include_router(schema_router)
developer_router.include_router(schema_intelligence_router)
developer_router.include_router(validation_router)
developer_router.include_router(webhooks_router)

__all__ = ['developer_router']
