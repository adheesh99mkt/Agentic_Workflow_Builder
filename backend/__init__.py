"""
Backend Package

Main backend package for the Agentic Workflow Builder application.
This package contains all the core backend functionality including API endpoints,
business logic services, data models, and system utilities.

Subpackages:
- adapters: External service adapters and integrations
- agents: AI agent implementations and engines
- api: FastAPI routers and endpoints
- blueprints: Application blueprints and templates
- middleware: Custom middleware components
- migrations: Database migration scripts
- models: Database models and schemas
- scripts: Utility scripts and tools
- services: Business logic services
- utils: Utility functions and helpers
- workers: Background task workers
"""

__version__ = "1.0.0"
__author__ = "SGS Tech Solutions"

# Import main configuration and utilities
from backend.config import settings
from backend.database import get_db, init_db, set_workspace_context


__all__ = [
    'app',
    'settings',
    'get_db',
    'set_workspace_context',
    'init_db'
]