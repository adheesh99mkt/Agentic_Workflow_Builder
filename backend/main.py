"""
Main FastAPI Application
AI Platform - Multi-Tenant Agentic Workflow Builder
"""

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import logging
import sys

from config import settings
from database import init_db, close_db
from agents.base import agent_registry
from agents.report_agent import ReportAgentEngine
from agents.analysis_agent import AnalysisAgentEngine
from agents.domain_expert_agent import DomainExpertEngine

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
    description="Enterprise Multi-Tenant B2B AI Agent Workflow Platform with Schema Intelligence, Builder Architecture, and MCP Memory",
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

# URL-based permission checking middleware (returns 404 for unauthorized)
from middleware.permissions import permission_middleware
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


# Import routers
from api import tenants, users, agents, schema, executions, templates, sessions, onboarding, roles, auth, invitations
from api import builders, validation, schema_intelligence, webhooks, platform_admin, usage, monitoring

# Register routers - Core
app.include_router(auth.router, prefix="/api/v1/auth", tags=["Auth"])
app.include_router(tenants.router, prefix="/api/v1/tenants", tags=["Tenants"])
app.include_router(users.router, prefix="/api/v1/users", tags=["Users"])
app.include_router(roles.router, prefix="/api/v1/roles", tags=["Roles"])
app.include_router(invitations.router, prefix="/api/v1/invitations", tags=["Invitations"])
app.include_router(onboarding.router, prefix="/api/v1/onboarding", tags=["Onboarding"])

# Register routers - Schema Intelligence
app.include_router(schema.router, prefix="/api/v1/schema", tags=["Schema"])
app.include_router(schema_intelligence.router, prefix="/api/v1/schema-intelligence", tags=["Schema Intelligence"])

# Register routers - Builder Orchestration
app.include_router(builders.router, prefix="/api/v1/builders", tags=["Builders"])
app.include_router(validation.router, prefix="/api/v1/validation", tags=["Validation"])

# Register routers - Agent Lifecycle
app.include_router(agents.router, prefix="/api/v1/agents", tags=["Agents"])
app.include_router(sessions.router, prefix="/api/v1/sessions", tags=["Sessions"])
app.include_router(executions.router, prefix="/api/v1/executions", tags=["Executions"])
app.include_router(templates.router, prefix="/api/v1/templates", tags=["Templates"])

# Register routers - B2B Integration
app.include_router(webhooks.router, prefix="/api/v1/webhooks", tags=["Webhooks"])
app.include_router(platform_admin.router, prefix="/api/v1/platform", tags=["Platform Admin"])
app.include_router(usage.router, prefix="/api/v1/usage", tags=["Usage"])

# Register routers - Monitoring & Observability
app.include_router(monitoring.router, prefix="/api/v1/monitoring", tags=["Monitoring"])


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "main:app",
        host=settings.backend_host,
        port=settings.backend_port,
        reload=settings.debug,
        log_level=settings.log_level.lower()
    )
