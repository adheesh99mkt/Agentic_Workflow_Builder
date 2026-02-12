"""
Usage Tracking Service
Tracks resource usage for billing, quota enforcement, and analytics.

Tracked Metrics:
- Agent executions (count)
- LLM tokens consumed (input + output)
- Query execution time (milliseconds)
- Storage used (GB)
- API calls (count)
- Schema scans (count)

Features:
- Real-time usage recording
- Aggregated metrics by time period
- Quota enforcement hooks
- Usage-based billing data export
"""

import logging
from typing import Dict, Any, Optional, List
from datetime import datetime, timedelta
from decimal import Decimal
import uuid

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_
from models import UsageMetric, Tenant

logger = logging.getLogger(__name__)


class UsageTracker:
    """
    Service for tracking and aggregating resource usage metrics.
    """

    # Metric type constants
    EXECUTIONS = "executions"
    LLM_TOKENS = "llm_tokens"
    LLM_INPUT_TOKENS = "llm_input_tokens"
    LLM_OUTPUT_TOKENS = "llm_output_tokens"
    QUERY_TIME_MS = "query_time_ms"
    STORAGE_GB = "storage_gb"
    API_CALLS = "api_calls"
    SCHEMA_SCANS = "schema_scans"

    async def record(
        self,
        db: AsyncSession,
        tenant_id: str,
        metric_type: str,
        value: float,
        period_start: Optional[datetime] = None,
        period_end: Optional[datetime] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Record a usage metric.

        Args:
            db: Database session
            tenant_id: Tenant UUID
            metric_type: Type of metric
            value: Metric value
            period_start: Period start (defaults to now)
            period_end: Period end (defaults to now)
            metadata: Optional metadata

        Returns:
            Metric ID
        """
        try:
            if not period_start:
                period_start = datetime.utcnow()
            if not period_end:
                period_end = datetime.utcnow()

            metric = UsageMetric(
                id=uuid.uuid4(),
                tenant_id=uuid.UUID(tenant_id),
                metric_type=metric_type,
                value=Decimal(str(value)),
                period_start=period_start,
                period_end=period_end
            )

            db.add(metric)
            await db.commit()

            logger.debug(
                f"Recorded usage: tenant={tenant_id}, "
                f"type={metric_type}, value={value}"
            )

            return str(metric.id)

        except Exception as e:
            logger.error(f"Failed to record usage metric: {e}")
            await db.rollback()
            return ""

    async def record_execution(
        self,
        db: AsyncSession,
        tenant_id: str,
        execution_time_ms: Optional[int] = None,
        token_usage: Optional[int] = None,
        input_tokens: Optional[int] = None,
        output_tokens: Optional[int] = None
    ):
        """
        Record agent execution usage.

        Args:
            db: Database session
            tenant_id: Tenant UUID
            execution_time_ms: Execution duration
            token_usage: Total tokens (if input/output not split)
            input_tokens: Input tokens
            output_tokens: Output tokens
        """
        try:
            # Record execution count
            await self.record(db, tenant_id, self.EXECUTIONS, 1)

            # Record query time if provided
            if execution_time_ms:
                await self.record(
                    db, tenant_id, self.QUERY_TIME_MS, execution_time_ms
                )

            # Record token usage
            if input_tokens and output_tokens:
                await self.record(
                    db, tenant_id, self.LLM_INPUT_TOKENS, input_tokens
                )
                await self.record(
                    db, tenant_id, self.LLM_OUTPUT_TOKENS, output_tokens
                )
                total_tokens = input_tokens + output_tokens
                await self.record(
                    db, tenant_id, self.LLM_TOKENS, total_tokens
                )
            elif token_usage:
                await self.record(
                    db, tenant_id, self.LLM_TOKENS, token_usage
                )

            logger.debug(f"Recorded execution usage for tenant {tenant_id}")

        except Exception as e:
            logger.error(f"Failed to record execution usage: {e}")

    async def record_api_call(
        self,
        db: AsyncSession,
        tenant_id: str,
        endpoint: Optional[str] = None
    ):
        """
        Record API call usage.

        Args:
            db: Database session
            tenant_id: Tenant UUID
            endpoint: Optional API endpoint
        """
        try:
            await self.record(db, tenant_id, self.API_CALLS, 1)
            logger.debug(f"Recorded API call for tenant {tenant_id}")

        except Exception as e:
            logger.error(f"Failed to record API call: {e}")

    async def record_schema_scan(
        self,
        db: AsyncSession,
        tenant_id: str,
        table_count: Optional[int] = None
    ):
        """
        Record schema scan usage.

        Args:
            db: Database session
            tenant_id: Tenant UUID
            table_count: Number of tables scanned
        """
        try:
            await self.record(db, tenant_id, self.SCHEMA_SCANS, 1)

            if table_count:
                # Could track table count separately if needed
                pass

            logger.debug(f"Recorded schema scan for tenant {tenant_id}")

        except Exception as e:
            logger.error(f"Failed to record schema scan: {e}")

    async def get_usage_summary(
        self,
        db: AsyncSession,
        tenant_id: str,
        period_days: int = 30
    ) -> Dict[str, Any]:
        """
        Get aggregated usage summary for a tenant.

        Args:
            db: Database session
            tenant_id: Tenant UUID
            period_days: Number of days to aggregate

        Returns:
            Usage summary dict
        """
        try:
            period_start = datetime.utcnow() - timedelta(days=period_days)

            # Query all metrics for the period
            result = await db.execute(
                select(UsageMetric).where(
                    and_(
                        UsageMetric.tenant_id == uuid.UUID(tenant_id),
                        UsageMetric.period_start >= period_start
                    )
                )
            )
            metrics = result.scalars().all()

            # Aggregate by metric type
            summary = {
                "tenant_id": tenant_id,
                "period_days": period_days,
                "period_start": period_start.isoformat(),
                "period_end": datetime.utcnow().isoformat(),
                "metrics": {}
            }

            # Group by metric type
            by_type: Dict[str, List[Decimal]] = {}
            for metric in metrics:
                if metric.metric_type not in by_type:
                    by_type[metric.metric_type] = []
                by_type[metric.metric_type].append(metric.value)

            # Calculate aggregates
            for metric_type, values in by_type.items():
                summary["metrics"][metric_type] = {
                    "total": float(sum(values)),
                    "count": len(values),
                    "average": float(sum(values) / len(values)) if values else 0
                }

            # Add human-readable labels
            summary["executions"] = summary["metrics"].get(self.EXECUTIONS, {}).get("total", 0)
            summary["total_tokens"] = summary["metrics"].get(self.LLM_TOKENS, {}).get("total", 0)
            summary["api_calls"] = summary["metrics"].get(self.API_CALLS, {}).get("total", 0)

            return summary

        except Exception as e:
            logger.error(f"Failed to get usage summary: {e}")
            return {"error": str(e)}

    async def get_usage_by_day(
        self,
        db: AsyncSession,
        tenant_id: str,
        metric_type: str,
        days: int = 30
    ) -> List[Dict[str, Any]]:
        """
        Get daily usage breakdown for a specific metric.

        Args:
            db: Database session
            tenant_id: Tenant UUID
            metric_type: Type of metric
            days: Number of days

        Returns:
            List of daily usage records
        """
        try:
            period_start = datetime.utcnow() - timedelta(days=days)

            result = await db.execute(
                select(UsageMetric).where(
                    and_(
                        UsageMetric.tenant_id == uuid.UUID(tenant_id),
                        UsageMetric.metric_type == metric_type,
                        UsageMetric.period_start >= period_start
                    )
                ).order_by(UsageMetric.period_start)
            )
            metrics = result.scalars().all()

            # Group by day
            by_day: Dict[str, List[Decimal]] = {}
            for metric in metrics:
                day_key = metric.period_start.strftime("%Y-%m-%d")
                if day_key not in by_day:
                    by_day[day_key] = []
                by_day[day_key].append(metric.value)

            # Format results
            daily_usage = [
                {
                    "date": day,
                    "total": float(sum(values)),
                    "count": len(values)
                }
                for day, values in sorted(by_day.items())
            ]

            return daily_usage

        except Exception as e:
            logger.error(f"Failed to get daily usage: {e}")
            return []

    async def check_quota(
        self,
        db: AsyncSession,
        tenant_id: str,
        metric_type: str,
        quota_limit: float,
        period_hours: int = 24
    ) -> Dict[str, Any]:
        """
        Check if tenant is within quota limits.

        Args:
            db: Database session
            tenant_id: Tenant UUID
            metric_type: Type of metric to check
            quota_limit: Maximum allowed value
            period_hours: Time period for quota

        Returns:
            Quota check result
        """
        try:
            period_start = datetime.utcnow() - timedelta(hours=period_hours)

            result = await db.execute(
                select(func.sum(UsageMetric.value)).where(
                    and_(
                        UsageMetric.tenant_id == uuid.UUID(tenant_id),
                        UsageMetric.metric_type == metric_type,
                        UsageMetric.period_start >= period_start
                    )
                )
            )
            current_usage = result.scalar() or Decimal(0)

            current_usage_float = float(current_usage)
            remaining = quota_limit - current_usage_float
            percentage_used = (current_usage_float / quota_limit * 100) if quota_limit > 0 else 0

            return {
                "tenant_id": tenant_id,
                "metric_type": metric_type,
                "quota_limit": quota_limit,
                "current_usage": current_usage_float,
                "remaining": remaining,
                "percentage_used": round(percentage_used, 2),
                "within_quota": current_usage_float <= quota_limit,
                "period_hours": period_hours
            }

        except Exception as e:
            logger.error(f"Failed to check quota: {e}")
            return {"error": str(e)}

    async def get_billing_data(
        self,
        db: AsyncSession,
        tenant_id: str,
        billing_period_start: datetime,
        billing_period_end: datetime
    ) -> Dict[str, Any]:
        """
        Get usage data for billing period.

        Args:
            db: Database session
            tenant_id: Tenant UUID
            billing_period_start: Billing period start
            billing_period_end: Billing period end

        Returns:
            Billing data summary
        """
        try:
            result = await db.execute(
                select(UsageMetric).where(
                    and_(
                        UsageMetric.tenant_id == uuid.UUID(tenant_id),
                        UsageMetric.period_start >= billing_period_start,
                        UsageMetric.period_end <= billing_period_end
                    )
                )
            )
            metrics = result.scalars().all()

            # Aggregate by type
            billing_data = {
                "tenant_id": tenant_id,
                "billing_period_start": billing_period_start.isoformat(),
                "billing_period_end": billing_period_end.isoformat(),
                "usage": {}
            }

            by_type: Dict[str, Decimal] = {}
            for metric in metrics:
                if metric.metric_type not in by_type:
                    by_type[metric.metric_type] = Decimal(0)
                by_type[metric.metric_type] += metric.value

            billing_data["usage"] = {
                metric_type: float(total)
                for metric_type, total in by_type.items()
            }

            return billing_data

        except Exception as e:
            logger.error(f"Failed to get billing data: {e}")
            return {"error": str(e)}


# Global instance
usage_tracker = UsageTracker()
