"""
Usage API
Query usage metrics for billing, quota monitoring, and analytics.

Endpoints:
- GET /usage/summary - Get usage summary
- GET /usage/daily - Get daily usage breakdown
- GET /usage/quota - Check quota status
- GET /usage/billing - Get billing period data
"""

import logging
from datetime import datetime, timedelta
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from backend.database import get_db
from backend.middleware.auth import get_current_user, TokenData
from backend.models import User, Workspace
from backend.services.administration.usage_tracker import usage_tracker_service
from sqlalchemy import select
import uuid

logger = logging.getLogger(__name__)

usage_router = APIRouter(prefix="/usage", tags=["usage"])


# ==================== Response Models ====================

class UsageSummaryResponse(BaseModel):
    workspace_id: str
    period_days: int
    period_start: str
    period_end: str
    executions: float
    total_tokens: float
    api_calls: float
    metrics: dict


class DailyUsageResponse(BaseModel):
    date: str
    total: float
    count: int


class QuotaCheckResponse(BaseModel):
    workspace_id: str
    metric_type: str
    quota_limit: float
    current_usage: float
    remaining: float
    percentage_used: float
    within_quota: bool
    period_hours: int


# ==================== API Endpoints ====================

@usage_router.get("/summary", response_model=UsageSummaryResponse)
async def get_usage_summary(
    period_days: int = Query(30, ge=1, le=365, description="Number of days to aggregate"),
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """
    Get aggregated usage summary for the current workspace.

    Returns usage metrics including:
    - Total executions
    - Total LLM tokens consumed
    - API calls
    - Query execution time
    """
    if not current_user.workspace_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Workspace ID required"
        )

    summary = await usage_tracker.get_usage_summary(
        db, current_user.workspace_id, period_days
    )

    if "error" in summary:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=summary["error"]
        )

    return UsageSummaryResponse(**summary)


@usage_router.get("/daily", response_model=list[DailyUsageResponse])
async def get_daily_usage(
    metric_type: str = Query(..., description="Metric type to query"),
    days: int = Query(30, ge=1, le=365, description="Number of days"),
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """
    Get daily breakdown of usage for a specific metric.

    Metric types:
    - executions
    - llm_tokens
    - llm_input_tokens
    - llm_output_tokens
    - query_time_ms
    - api_calls
    - schema_scans
    """
    if not current_user.workspace_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Workspace ID required"
        )

    # Validate metric type
    valid_metrics = [
        "executions",
        "llm_tokens",
        "llm_input_tokens",
        "llm_output_tokens",
        "query_time_ms",
        "api_calls",
        "schema_scans"
    ]

    if metric_type not in valid_metrics:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid metric type. Must be one of: {', '.join(valid_metrics)}"
        )

    daily_usage = await usage_tracker.get_usage_by_day(
        db, current_user.workspace_id, metric_type, days
    )

    return [DailyUsageResponse(**item) for item in daily_usage]


@usage_router.get("/quota", response_model=QuotaCheckResponse)
async def check_quota(
    metric_type: str = Query(..., description="Metric type to check"),
    quota_limit: float = Query(..., description="Quota limit"),
    period_hours: int = Query(24, ge=1, le=720, description="Period in hours"),
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """
    Check if workspace is within quota limits for a specific metric.

    Returns current usage, remaining quota, and percentage used.
    """
    if not current_user.workspace_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Workspace ID required"
        )

    quota_check = await usage_tracker.check_quota(
        db, current_user.workspace_id, metric_type, quota_limit, period_hours
    )

    if "error" in quota_check:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=quota_check["error"]
        )

    return QuotaCheckResponse(**quota_check)


@usage_router.get("/billing")
async def get_billing_data(
    billing_period_start: Optional[str] = Query(
        None,
        description="Billing period start (ISO format)"
    ),
    billing_period_end: Optional[str] = Query(
        None,
        description="Billing period end (ISO format)"
    ),
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """
    Get usage data for a billing period.

    If no dates provided, defaults to current month.
    """
    if not current_user.workspace_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Workspace ID required"
        )

    # Default to current month if not provided
    if not billing_period_start:
        now = datetime.utcnow()
        period_start = datetime(now.year, now.month, 1)
    else:
        try:
            period_start = datetime.fromisoformat(billing_period_start)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid billing_period_start format. Use ISO format (YYYY-MM-DD)"
            )

    if not billing_period_end:
        # End of current month
        now = datetime.utcnow()
        if now.month == 12:
            period_end = datetime(now.year + 1, 1, 1) - timedelta(seconds=1)
        else:
            period_end = datetime(now.year, now.month + 1, 1) - timedelta(seconds=1)
    else:
        try:
            period_end = datetime.fromisoformat(billing_period_end)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid billing_period_end format. Use ISO format (YYYY-MM-DD)"
            )

    billing_data = await usage_tracker.get_billing_data(
        db, current_user.workspace_id, period_start, period_end
    )

    if "error" in billing_data:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=billing_data["error"]
        )

    return billing_data


@usage_router.get("/metrics/types")
async def get_metric_types(
    current_user: TokenData = Depends(get_current_user)
):
    """
    Get list of available metric types for tracking.
    """
    return {
        "metric_types": [
            {
                "key": "executions",
                "name": "Agent Executions",
                "unit": "count",
                "description": "Number of agent executions"
            },
            {
                "key": "llm_tokens",
                "name": "LLM Tokens",
                "unit": "tokens",
                "description": "Total LLM tokens consumed (input + output)"
            },
            {
                "key": "llm_input_tokens",
                "name": "LLM Input Tokens",
                "unit": "tokens",
                "description": "LLM input tokens"
            },
            {
                "key": "llm_output_tokens",
                "name": "LLM Output Tokens",
                "unit": "tokens",
                "description": "LLM output tokens"
            },
            {
                "key": "query_time_ms",
                "name": "Query Execution Time",
                "unit": "milliseconds",
                "description": "Database query execution time"
            },
            {
                "key": "api_calls",
                "name": "API Calls",
                "unit": "count",
                "description": "Number of API calls made"
            },
            {
                "key": "schema_scans",
                "name": "Schema Scans",
                "unit": "count",
                "description": "Number of schema scans performed"
            }
        ]
    }
