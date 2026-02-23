"""
Main FastAPI Application
AI Platform - Multi-Workspace Agentic Workflow Builder
"""

from fastapi import FastAPI, Request, status, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import logging
import sys
import os

# Add parent directory to Python path for backend module resolution
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.api.administration import workspaces
from backend.config import settings
from backend.database import init_db, close_db, run_migration_009, run_migration_010
from backend.scripts.seed import seed_db
from backend.agents.base import agent_registry
from backend.agents.report_agent import ReportAgentEngine
from backend.agents.analysis_agent import AnalysisAgentEngine
from backend.agents.domain_expert_agent import DomainExpertEngine

from backend.api.studio import agents, executions, templates
from backend.api.developer import schema, validation, schema_intelligence, webhooks
from backend.api.home import sessions, monitoring, usage
from backend.api.profile import auth
from backend.api.settings import settings as api_settings
from backend.api.studio import builders
from backend.api.administration import platform_admin, consumers

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.log_level),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager
    Handles startup and shutdown events
    """
    # Startup
    logger.info("Starting AI Platform...")
    
    # Initialize database
    await init_db()
    await run_migration_009()
    await run_migration_010()
    await seed_db()

    # Register agent engines (all 3 builders at same hierarchy)
    agent_registry.register("report", ReportAgentEngine)
    agent_registry.register("analysis", AnalysisAgentEngine)
    agent_registry.register("domain", DomainExpertEngine)
    logger.info(f"Registered agent engines: {agent_registry.list_engines()}")
    
    logger.info("AI Platform started successfully")
    
    yield
    
    # Shutdown
    logger.info("Shutting down AI Platform...")
    await close_db()
    logger.info("AI Platform shut down")


# Create FastAPI app
app = FastAPI(
    title="B2B AI Agent Workflow Platform",
    description="Enterprise Multi-Workspace B2B AI Agent Workflow Platform with Schema Intelligence, Builder Architecture, and MCP Memory",
    version="2.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Import middleware components
from backend.middleware.permissions import permission_middleware
from backend.middleware.workspaces import workspace_middleware

# Register middleware in proper order
# 1. Workspace isolation middleware first (sets workspace context for RLS)
app.middleware("http")(workspace_middleware)
# 2. Permission middleware second
app.middleware("http")(permission_middleware)


# Health check endpoint
@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "environment": settings.environment,
        "version": "2.0.0",
        "builders": agent_registry.list_engines()
    }


# Root endpoint
@app.get("/", tags=["Root"])
async def root():
    """Root endpoint"""
    return {
        "message": "B2B AI Agent Workflow Platform API",
        "version": "2.0.0",
        "docs": "/docs",
        "builders": agent_registry.list_engines()
    }


# HTTP Exception handler (must be before global exception handler)
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Handle HTTP exceptions (like 401, 404, etc.)"""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "detail": exc.detail
        }
    )

# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Handle all unhandled exceptions"""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "detail": "Internal server error",
            "error": str(exc) if settings.debug else "An error occurred"
        }
    )


# Import routers directly from individual files (no circular imports)

# Administration routers
from backend.api.administration.users import users_router
from backend.api.administration.platform_admin import platform_admin_router

from backend.api.administration.consumers import consumers_router
from backend.api.administration.roles import roles_router
from backend.api.administration.invitations import invitations_router

from backend.api.administration.onboarding import onboarding_router
from backend.api.administration.workspaces import workspaces_router 

# Studio routers
from backend.api.studio.agents import agents_router
from backend.api.studio.builders import builders_router
from backend.api.studio.executions import executions_router
from backend.api.studio.templates import templates_router

# Developer routers
from backend.api.developer.schema_intelligence import schema_intelligence_router
from backend.api.developer.validation import validation_router
from backend.api.developer.schema import schema_router
from backend.api.developer.webhooks import webhooks_router

# Home routers
from backend.api.home.sessions import sessions_router
from backend.api.home.monitoring import monitoring_router
from backend.api.home.usage import usage_router

# Profile routers
from backend.api.profile.auth import auth_router

# Settings routers
from backend.api.settings.settings import settings_router
from backend.api.settings.theme import theme_router

# Setup menu system automatically
from backend.scripts.setup_menu_system import setup_menu_system_sync
logger.info("Setting up menu system...")
menu_setup_success = setup_menu_system_sync()
if menu_setup_success:
    logger.info("✅ Menu system setup completed successfully")
else:
    logger.warning("⚠️  Menu system setup failed - some features may not work properly")

# Setup menu-based dynamic routing
from backend.utils.menu_based_router import setup_menu_based_routing, add_future_routes_for_item

@app.on_event("startup")    
async def setup_dynamic_routing():
    """Setup dynamic routing based on menu URL patterns"""
    try:
        # Register menu-based routes
        registered_routes = setup_menu_based_routing(app)
    except Exception as e:
        pass

from fastapi import Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession
from backend.database import get_db



# Include all routers with correct full paths
# Using the direct import approach that avoids circular imports
# Each router knows its base path, we just add the API version prefix

# Administration endpoints (full path: /api/v1/...)
app.include_router(workspaces_router, prefix="/api/v1")
app.include_router(users_router, prefix="/api/v1")
app.include_router(platform_admin_router, prefix="/api/v1")
app.include_router(consumers_router, prefix="/api/v1")
app.include_router(roles_router, prefix="/api/v1")
app.include_router(invitations_router, prefix="/api/v1")
app.include_router(onboarding_router, prefix="/api/v1")

# Studio endpoints (full path: /api/v1/...)
app.include_router(agents_router, prefix="/api/v1")
app.include_router(builders_router, prefix="/api/v1")
app.include_router(executions_router, prefix="/api/v1")
app.include_router(templates_router, prefix="/api/v1")

# Developer endpoints (full path: /api/v1/...)
app.include_router(schema_intelligence_router, prefix="/api/v1")
app.include_router(validation_router, prefix="/api/v1")
app.include_router(schema_router, prefix="/api/v1")
app.include_router(webhooks_router, prefix="/api/v1")

# Home endpoints (full path: /api/v1/...)
app.include_router(sessions_router, prefix="/api/v1")
app.include_router(monitoring_router, prefix="/api/v1")
app.include_router(usage_router, prefix="/api/v1")

# Profile endpoints (full path: /api/v1/...)
app.include_router(auth_router, prefix="/api/v1")

# Settings endpoints (full path: /api/v1/...)
app.include_router(settings_router, prefix="/api/v1")
app.include_router(theme_router, prefix="/api/v1")



if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.backend_host,
        port=settings.backend_port,
        reload=settings.debug,
        log_level=settings.log_level.lower()
    )
