"""
Studio API Routers

This module provides FastAPI routers for agent and template studio functionality
including agent management, execution, and template operations. The studio module
enables users to create, configure, execute, and manage AI agents and templates
through a comprehensive development environment.

Core Modules:
- agents: Agent creation, management, lifecycle operations, and configuration
- builders: Builder configuration, management, and orchestration systems
- executions: Agent execution tracking, monitoring, and management
- templates: Template creation, management, and reusable component library

System Architecture:
- Studio APIs provide comprehensive agent development and execution functionality
- Template management for reusable agent configurations and patterns
- Execution tracking and real-time monitoring of agent performance
- Builder orchestration and management for complex workflow automation
- Integration with agent execution engines and monitoring systems

Usage Example:
    from backend.api.studio import router as studio_router
    app.include_router(studio_router, prefix="/api/v1/studio", tags=["studio"])

The studio module enables:
- Rapid agent development through template-based creation
- Comprehensive agent lifecycle management from creation to execution
- Real-time monitoring and tracking of agent performance
- Reusable template library for consistent agent configurations
- Workflow orchestration and complex automation capabilities
"""

from fastapi import APIRouter

# Import individual routers
from backend.api.studio.agents import agents_router
from backend.api.studio.builders import builders_router
from backend.api.studio.executions import executions_router
from backend.api.studio.templates import templates_router

# Create main studio router
studio_router = APIRouter(prefix="/studio", tags=["studio"])

# Include all sub-routers
studio_router.include_router(agents_router)
studio_router.include_router(builders_router)
studio_router.include_router(executions_router)
studio_router.include_router(templates_router)

__all__ = ['studio_router']
