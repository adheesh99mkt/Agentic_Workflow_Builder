"""
Home API Routers

This module provides FastAPI routers for dashboard and home page functionality
including monitoring, session management, and usage tracking. The home module
serves as the central dashboard for users to monitor system health, track
activity, and manage their sessions.

Core Modules:
- monitoring: System monitoring, health checks, and performance metrics
- sessions: User session management, tracking, and active session monitoring
- usage: Resource usage tracking, analytics, and consumption reporting

System Architecture:
- Home APIs provide comprehensive dashboard and monitoring functionality
- Session management for tracking active user connections and activity
- Usage analytics for monitoring resource consumption and system performance
- Health check endpoints for system status and availability monitoring
- Real-time metrics and performance data aggregation

Usage Example:
    from backend.api.home import router as home_router
    app.include_router(home_router, prefix="/api/v1/home", tags=["home"])

The home module enables:
- Real-time system health monitoring and status reporting
- Comprehensive user session tracking and management
- Resource usage analytics and consumption tracking
- Performance metrics and system monitoring dashboards
- Centralized access to key platform metrics and insights
"""

from fastapi import APIRouter

# Import individual routers
from backend.api.home.monitoring import monitoring_router
from backend.api.home.sessions import sessions_router
from backend.api.home.usage import usage_router

# Create main home router
home_router = APIRouter(prefix="/home", tags=["home"])

# Include all sub-routers
home_router.include_router(monitoring_router)
home_router.include_router(sessions_router)
home_router.include_router(usage_router)

__all__ = ['home_router']
