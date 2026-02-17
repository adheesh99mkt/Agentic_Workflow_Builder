"""
Refactored main.py with Dynamic Menu-Driven Routing
Shows how to replace hardcoded router prefixes with dynamic routing
"""
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import logging
import sys

# Import existing modules
from backend.api.administration import workspaces
from backend.config import settings
from backend.database import init_db, close_db, AsyncSessionLocal
from backend.seed import seed_db
from backend.agents.base import agent_registry

# Import new dynamic routing system
from backend.utils.menu_driven_router import setup_menu_driven_routing

# Import existing API modules (these will be gradually migrated)
from backend.api import (
    users, agents, schema, executions, templates, sessions, 
    roles, auth, invitations, settings as api_settings,
    builders, validation, schema_intelligence, webhooks, 
    platform_admin, usage, monitoring, consumers
)
# Import fixed onboarding (temporary - will be migrated to dynamic routing)
from backend.api.other import fixed_onboarding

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
    Application lifespan manager with dynamic routing setup
    """
    # Startup
    logger.info("Starting AI Platform with Dynamic Routing...")
    
    # Initialize database
    await init_db()
    await seed_db()
    
    # Initialize dynamic menu-driven routing
    async with AsyncSessionLocal() as db:
        try:
            registered_routes = await setup_menu_driven_routing(app, db)
            logger.info(f"✅ Dynamic routing initialized with {registered_routes} routes")
        except Exception as e:
            logger.error(f"❌ Failed to initialize dynamic routing: {e}")
            # Continue startup even if dynamic routing fails
            pass
    
    # Register agents
    agent_registry.register("report", ReportAgentEngine)
    agent_registry.register("analysis", AnalysisAgentEngine)
    agent_registry.register("domain_expert", DomainExpertEngine)
    
    logger.info("✅ AI Platform started successfully")
    
    yield
    
    # Shutdown
    logger.info("Shutting down AI Platform...")
    await close_db()
    logger.info("✅ AI Platform shut down successfully")

# Create FastAPI app
app = FastAPI(
    title="AI Platform API",
    description="Multi-Workspace Agentic Workflow Builder API",
    version="1.0.0",
    lifespan=lifespan,
    openapi_tags=[
        {"name": "Auth", "description": "Authentication endpoints"},
        {"name": "Users", "description": "User management"},
        {"name": "Workspaces", "description": "Workspace management"},
        {"name": "Roles", "description": "Role and permission management"},
        {"name": "Agents", "description": "AI agent orchestration"},
        {"name": "Schema", "description": "Database schema management"},
        {"name": "Builders", "description": "Workflow builder endpoints"},
        {"name": "Platform Admin", "description": "Platform administration"},
    ]
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["X-Total-Count"]
)

# === DYNAMIC ROUTING SETUP ===
# This replaces the hardcoded router registration below

# === LEGACY HARDCODED ROUTER REGISTRATION (TO BE REMOVED) ===
# The following hardcoded routes should be gradually migrated to dynamic routing

# Core API routes (will be migrated to dynamic routing)
# app.include_router(workspaces.router, prefix="/api/v1/workspaces", tags=["Workspaces"])
# app.include_router(users.router, prefix="/api/v1/users", tags=["Users"])
# app.include_router(roles.router, prefix="/api/v1/roles", tags=["Roles"])
# app.include_router(auth.router, prefix="/api/v1/auth", tags=["Auth"])

# Schema Intelligence routes (will be migrated)
# app.include_router(schema.router, prefix="/api/v1/schema", tags=["Schema"])
# app.include_router(schema_intelligence.router, prefix="/api/v1/schema-intelligence", tags=["Schema Intelligence"])

# Builder routes (will be migrated)
# app.include_router(builders.router, prefix="/api/v1/builders", tags=["Builders"])
# app.include_router(validation.router, prefix="/api/v1/validation", tags=["Validation"])

# Administration routes (will be migrated)
# app.include_router(platform_admin.router, prefix="/api/v1/platform-admin", tags=["Platform Admin"])
# app.include_router(consumers.router, prefix="/api/v1/consumers", tags=["Consumers"])

# === TEMPORARY ROUTES (will be migrated) ===
# Keep essential routes that aren't menu-driven yet
app.include_router(agents.router, prefix="/api/v1/agents", tags=["Agents"])
app.include_router(executions.router, prefix="/api/v1/executions", tags=["Executions"])
app.include_router(templates.router, prefix="/api/v1/templates", tags=["Templates"])
app.include_router(sessions.router, prefix="/api/v1/sessions", tags=["Sessions"])
app.include_router(invitations.router, prefix="/api/v1/invitations", tags=["Invitations"])
app.include_router(webhooks.router, prefix="/api/v1/webhooks", tags=["Webhooks"])
app.include_router(usage.router, prefix="/api/v1/usage", tags=["Usage"])
app.include_router(monitoring.router, prefix="/api/v1/monitoring", tags=["Monitoring"])

# === MIGRATION-READY ROUTES ===
# These routes use the new dynamic system and can be migrated easily
app.include_router(fixed_onboarding.router, prefix="/api/v1/onboarding", tags=["Onboarding"])

# Health check endpoint
@app.get("/health", tags=["System"])
async def health_check():
    return {"status": "healthy", "message": "AI Platform API is running"}

# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Global exception: {exc}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Internal server error"}
    )

# === MIGRATION ROADMAP ===
"""
Migration Strategy:

Phase 1: Dynamic Menu Items
- All routes defined in menu_items table are automatically registered
- URL patterns like "/api/v1/dashboard", "/api/v1/agents" are handled dynamically

Phase 2: Core API Migration
- Migrate workspaces, users, roles to menu-driven routing
- Update menu_items table with proper URL patterns

Phase 3: Complete Migration
- Remove all hardcoded router registrations
- All routes managed through menu system
- Easy to add/remove features via database

Benefits:
✅ No hardcoded prefixes - menu items control URL structure
✅ Automatic route registration from database
✅ Easy feature management through admin interface
✅ Consistent with your existing menu architecture
✅ Maintains backward compatibility during migration
"""

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )