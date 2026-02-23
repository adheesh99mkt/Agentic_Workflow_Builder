"""
Monitoring API
Real-time monitoring dashboard for platform observability.

Endpoints:
- GET /monitoring/metrics - Get current system metrics
- GET /monitoring/executions - Get active executions
- GET /monitoring/errors - Get error distribution
- GET /monitoring/performance - Get performance stats
"""

import logging
from datetime import datetime, timedelta
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from pydantic import BaseModel, Field
from sqlalchemy import select, func, and_
from sqlalchemy.ext.asyncio import AsyncSession

from backend.database import get_db
from backend.middleware.auth import get_current_user, TokenData, require_role
from backend.models import (
    AgentExecution,
    Agent,
    User,
    Workspace,
    ExecutionStatus
)
from backend.services.administration.usage_tracker import usage_tracker_service
from backend.services.shared.job_queue import job_queue_service

logger = logging.getLogger(__name__)

monitoring_router = APIRouter(prefix="/monitoring", tags=["monitoring"])


# ==================== Response Models ====================

class SystemMetricsResponse(BaseModel):
    """System-wide metrics."""
    timestamp: str
    active_executions: int
    total_executions_24h: int
    success_rate: float
    avg_execution_time_ms: float
    total_tokens_24h: int
    error_rate: float
    queue_stats: dict

    class Config:
        json_schema_extra = {
            "example": {
                "timestamp": "2026-02-10T10:00:00Z",
                "active_executions": 5,
                "total_executions_24h": 120,
                "success_rate": 0.95,
                "avg_execution_time_ms": 1250.5,
                "total_tokens_24h": 45000,
                "error_rate": 0.05,
                "queue_stats": {
                    "total_jobs": 10,
                    "queued": 2,
                    "running": 3,
                    "completed": 5,
                    "failed": 0
                }
            }
        }


class ActiveExecutionResponse(BaseModel):
    """Active execution details."""
    id: str
    agent_id: str
    agent_name: str
    status: str
    started_at: Optional[str]
    duration_ms: Optional[int]
    user_email: str


class ErrorDistributionResponse(BaseModel):
    """Error distribution by type."""
    error_type: str
    count: int
    percentage: float
    recent_example: Optional[str]


class PerformanceStatsResponse(BaseModel):
    """Performance statistics."""
    metric: str
    avg: float
    min: float
    max: float
    p50: float
    p95: float
    p99: float


# ==================== API Endpoints ====================

@monitoring_router.get("/metrics", response_model=SystemMetricsResponse)
async def get_system_metrics(
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """
    Get current system metrics.

    Returns:
    - Active executions count
    - Total executions in last 24h
    - Success rate
    - Average execution time
    - Token consumption
    - Error rate
    - Job queue statistics
    """
    now = datetime.utcnow()
    time_24h_ago = now - timedelta(hours=24)

    # Filter by workspace if not platform admin
    is_platform_admin = "platform_admin" in current_user.roles
    workspace_filter = (
        True if is_platform_admin
        else AgentExecution.workspace_id == current_user.workspace_id
    )

    # Active executions
    active_result = await db.execute(
        select(func.count(AgentExecution.id)).where(
            and_(
                AgentExecution.status == ExecutionStatus.running,
                workspace_filter
            )
        )
    )
    active_executions = active_result.scalar() or 0

    # Total executions in 24h
    total_result = await db.execute(
        select(func.count(AgentExecution.id)).where(
            and_(
                AgentExecution.created_at >= time_24h_ago,
                workspace_filter
            )
        )
    )
    total_executions = total_result.scalar() or 0

    # Success rate
    success_result = await db.execute(
        select(func.count(AgentExecution.id)).where(
            and_(
                AgentExecution.created_at >= time_24h_ago,
                AgentExecution.status == ExecutionStatus.completed,
                workspace_filter
            )
        )
    )
    successful_executions = success_result.scalar() or 0

    success_rate = (
        successful_executions / total_executions
        if total_executions > 0
        else 0.0
    )

    # Average execution time
    avg_time_result = await db.execute(
        select(func.avg(AgentExecution.execution_time_ms)).where(
            and_(
                AgentExecution.created_at >= time_24h_ago,
                AgentExecution.status == ExecutionStatus.completed,
                AgentExecution.execution_time_ms.isnot(None),
                workspace_filter
            )
        )
    )
    avg_execution_time = float(avg_time_result.scalar() or 0.0)

    # Total tokens
    total_tokens_result = await db.execute(
        select(func.sum(AgentExecution.tokens_used)).where(
            and_(
                AgentExecution.created_at >= time_24h_ago,
                AgentExecution.tokens_used.isnot(None),
                workspace_filter
            )
        )
    )
    total_tokens = int(total_tokens_result.scalar() or 0)

    # Error rate
    failed_result = await db.execute(
        select(func.count(AgentExecution.id)).where(
            and_(
                AgentExecution.created_at >= time_24h_ago,
                AgentExecution.status == ExecutionStatus.failed,
                workspace_filter
            )
        )
    )
    failed_executions = failed_result.scalar() or 0

    error_rate = (
        failed_executions / total_executions
        if total_executions > 0
        else 0.0
    )

    # Job queue stats
    queue_stats = job_queue.get_queue_stats()

    return SystemMetricsResponse(
        timestamp=now.isoformat(),
        active_executions=active_executions,
        total_executions_24h=total_executions,
        success_rate=round(success_rate, 4),
        avg_execution_time_ms=round(avg_execution_time, 2),
        total_tokens_24h=total_tokens,
        error_rate=round(error_rate, 4),
        queue_stats=queue_stats
    )


@monitoring_router.get("/executions", response_model=list[ActiveExecutionResponse])
async def get_active_executions(
    limit: int = Query(20, ge=1, le=100, description="Max results"),
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """
    Get list of currently active executions.

    Shows real-time execution status for monitoring.
    """
    is_platform_admin = "platform_admin" in current_user.roles
    workspace_filter = (
        True if is_platform_admin
        else AgentExecution.workspace_id == current_user.workspace_id
    )

    # Query active executions with joins
    query = (
        select(AgentExecution, Agent, User)
        .join(Agent, AgentExecution.agent_id == Agent.id)
        .join(User, AgentExecution.user_id == User.id)
        .where(
            and_(
                AgentExecution.status.in_([
                    ExecutionStatus.running,
                    ExecutionStatus.pending
                ]),
                workspace_filter
            )
        )
        .order_by(AgentExecution.created_at.desc())
        .limit(limit)
    )

    result = await db.execute(query)
    rows = result.all()

    executions = []
    now = datetime.utcnow()

    for execution, agent, user in rows:
        duration_ms = None
        if execution.started_at:
            duration_ms = int((now - execution.started_at).total_seconds() * 1000)

        executions.append(ActiveExecutionResponse(
            id=str(execution.id),
            agent_id=str(execution.agent_id),
            agent_name=agent.name,
            status=execution.status.value,
            started_at=execution.started_at.isoformat() if execution.started_at else None,
            duration_ms=duration_ms,
            user_email=user.email
        ))

    return executions


@monitoring_router.get("/errors", response_model=list[ErrorDistributionResponse])
async def get_error_distribution(
    hours: int = Query(24, ge=1, le=168, description="Time window in hours"),
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """
    Get error distribution by error type.

    Categorizes errors and shows frequency distribution.
    """
    time_cutoff = datetime.utcnow() - timedelta(hours=hours)

    is_platform_admin = "platform_admin" in current_user.roles
    workspace_filter = (
        True if is_platform_admin
        else AgentExecution.workspace_id == current_user.workspace_id
    )

    # Get failed executions
    query = (
        select(AgentExecution)
        .where(
            and_(
                AgentExecution.created_at >= time_cutoff,
                AgentExecution.status == ExecutionStatus.failed,
                AgentExecution.error_message.isnot(None),
                workspace_filter
            )
        )
    )

    result = await db.execute(query)
    failed_executions = result.scalars().all()

    # Categorize errors
    error_categories = {}
    error_examples = {}

    for execution in failed_executions:
        error_msg = execution.error_message or "Unknown error"

        # Simple categorization
        if "syntax" in error_msg.lower() or "column" in error_msg.lower():
            category = "SQL Syntax Error"
        elif "timeout" in error_msg.lower():
            category = "Timeout"
        elif "connection" in error_msg.lower():
            category = "Connection Error"
        elif "permission" in error_msg.lower() or "denied" in error_msg.lower():
            category = "Permission Error"
        else:
            category = "Other"

        error_categories[category] = error_categories.get(category, 0) + 1

        # Store first example
        if category not in error_examples:
            error_examples[category] = error_msg[:200]

    # Calculate percentages
    total_errors = len(failed_executions)
    distribution = []

    for error_type, count in sorted(
        error_categories.items(),
        key=lambda x: x[1],
        reverse=True
    ):
        percentage = (count / total_errors * 100) if total_errors > 0 else 0.0

        distribution.append(ErrorDistributionResponse(
            error_type=error_type,
            count=count,
            percentage=round(percentage, 2),
            recent_example=error_examples.get(error_type)
        ))

    return distribution


@monitoring_router.get("/performance")
async def get_performance_stats(
    hours: int = Query(24, ge=1, le=168, description="Time window in hours"),
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """
    Get performance statistics.

    Returns:
    - Execution time percentiles
    - Token usage percentiles
    - Query performance breakdown
    """
    time_cutoff = datetime.utcnow() - timedelta(hours=hours)

    is_platform_admin = "platform_admin" in current_user.roles
    workspace_filter = (
        True if is_platform_admin
        else AgentExecution.workspace_id == current_user.workspace_id
    )

    # Get completed executions
    query = (
        select(AgentExecution)
        .where(
            and_(
                AgentExecution.created_at >= time_cutoff,
                AgentExecution.status == ExecutionStatus.completed,
                AgentExecution.execution_time_ms.isnot(None),
                workspace_filter
            )
        )
    )

    result = await db.execute(query)
    executions = result.scalars().all()

    if not executions:
        return {
            "message": "No completed executions in time window",
            "execution_time_ms": None,
            "token_usage": None
        }

    # Calculate execution time stats
    execution_times = sorted([e.execution_time_ms for e in executions])
    tokens_used = sorted([e.tokens_used for e in executions if e.tokens_used])

    def calculate_percentile(data, percentile):
        """Calculate percentile from sorted list."""
        if not data:
            return 0.0
        k = (len(data) - 1) * (percentile / 100)
        f = int(k)
        c = int(k) + 1
        if c >= len(data):
            return float(data[-1])
        return float(data[f] + (data[c] - data[f]) * (k - f))

    execution_time_stats = {
        "metric": "execution_time_ms",
        "avg": round(sum(execution_times) / len(execution_times), 2),
        "min": float(min(execution_times)),
        "max": float(max(execution_times)),
        "p50": round(calculate_percentile(execution_times, 50), 2),
        "p95": round(calculate_percentile(execution_times, 95), 2),
        "p99": round(calculate_percentile(execution_times, 99), 2)
    }

    token_stats = None
    if tokens_used:
        token_stats = {
            "metric": "tokens_used",
            "avg": round(sum(tokens_used) / len(tokens_used), 2),
            "min": float(min(tokens_used)),
            "max": float(max(tokens_used)),
            "p50": round(calculate_percentile(tokens_used, 50), 2),
            "p95": round(calculate_percentile(tokens_used, 95), 2),
            "p99": round(calculate_percentile(tokens_used, 99), 2)
        }

    return {
        "time_window_hours": hours,
        "total_executions": len(executions),
        "execution_time_ms": execution_time_stats,
        "token_usage": token_stats
    }


@monitoring_router.get("/health")
async def get_health_status(
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """
    Get platform health status.

    Returns:
    - Database connectivity
    - Job queue status
    - Recent error rate
    - System health score
    """
    health_status = {
        "timestamp": datetime.utcnow().isoformat(),
        "status": "healthy",
        "checks": {}
    }

    # Database check
    try:
        await db.execute(select(1))
        health_status["checks"]["database"] = "healthy"
    except Exception as e:
        health_status["checks"]["database"] = f"unhealthy: {str(e)}"
        health_status["status"] = "degraded"

    # Job queue check
    queue_stats = job_queue.get_queue_stats()
    failed_rate = (
        queue_stats["failed"] / queue_stats["total_jobs"]
        if queue_stats["total_jobs"] > 0
        else 0.0
    )

    if failed_rate > 0.2:  # More than 20% failed
        health_status["checks"]["job_queue"] = "degraded"
        health_status["status"] = "degraded"
    else:
        health_status["checks"]["job_queue"] = "healthy"

    health_status["queue_stats"] = queue_stats

    # Recent error rate check (last hour)
    time_1h_ago = datetime.utcnow() - timedelta(hours=1)

    total_result = await db.execute(
        select(func.count(AgentExecution.id)).where(
            AgentExecution.created_at >= time_1h_ago
        )
    )
    total_recent = total_result.scalar() or 0

    failed_result = await db.execute(
        select(func.count(AgentExecution.id)).where(
            and_(
                AgentExecution.created_at >= time_1h_ago,
                AgentExecution.status == ExecutionStatus.failed
            )
        )
    )
    failed_recent = failed_result.scalar() or 0

    error_rate = failed_recent / total_recent if total_recent > 0 else 0.0

    if error_rate > 0.3:  # More than 30% errors
        health_status["checks"]["error_rate"] = "unhealthy"
        health_status["status"] = "unhealthy"
    elif error_rate > 0.1:  # More than 10% errors
        health_status["checks"]["error_rate"] = "degraded"
        if health_status["status"] == "healthy":
            health_status["status"] = "degraded"
    else:
        health_status["checks"]["error_rate"] = "healthy"

    health_status["recent_error_rate"] = round(error_rate, 4)

    return health_status
