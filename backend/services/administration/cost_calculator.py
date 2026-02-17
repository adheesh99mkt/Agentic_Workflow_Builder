"""
Cost Calculator Service
Calculates costs for LLM usage, executions, and storage for billing.

Features:
- Per-workspace cost tracking
- Multiple pricing models (GPT-4, GPT-3.5, etc.)
- Cost breakdown by resource type
- Monthly/custom period cost reports
- Cost projections based on usage trends
"""

import logging
from datetime import datetime, timedelta
from typing import Dict, Any, Optional
from decimal import Decimal
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_
import uuid

from backend.models import AgentExecution, UsageMetric, Workspace

logger = logging.getLogger(__name__)


# Pricing (in USD)
PRICING = {
    # LLM costs per 1K tokens
    "gpt-4": {
        "input": Decimal("0.03"),   # $0.03 per 1K input tokens
        "output": Decimal("0.06"),  # $0.06 per 1K output tokens
    },
    "gpt-4-turbo": {
        "input": Decimal("0.01"),
        "output": Decimal("0.03"),
    },
    "gpt-3.5-turbo": {
        "input": Decimal("0.0005"),
        "output": Decimal("0.0015"),
    },

    # Execution costs
    "executions": Decimal("0.001"),  # $0.001 per execution

    # Storage (per GB per month)
    "storage": Decimal("0.10"),  # $0.10 per GB/month

    # API calls
    "api_calls": Decimal("0.0001"),  # $0.0001 per API call
}


class CostCalculatorService:
    """
    Service for calculating and tracking costs.
    """

    def __init__(self):
        self.pricing = PRICING

    async def calculate_execution_cost(
        self,
        tokens_used: int,
        model: str = "gpt-4"
    ) -> Decimal:
        """
        Calculate cost for a single execution.

        Args:
            tokens_used: Total tokens consumed
            model: LLM model used

        Returns:
            Cost in USD
        """
        if model not in self.pricing:
            model = "gpt-4"  # Default

        # Assume 60% input, 40% output (rough estimate)
        input_tokens = int(tokens_used * 0.6)
        output_tokens = int(tokens_used * 0.4)

        input_cost = (Decimal(input_tokens) / 1000) * self.pricing[model]["input"]
        output_cost = (Decimal(output_tokens) / 1000) * self.pricing[model]["output"]

        return input_cost + output_cost

    async def calculate_monthly_cost(
        self,
        db: AsyncSession,
        workspace_id: str,
        year: Optional[int] = None,
        month: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Calculate total cost for a workspace for a month.

        Args:
            db: Database session
            workspace_id: Workspace UUID
            year: Year (defaults to current)
            month: Month (defaults to current)

        Returns:
            Cost breakdown dict
        """
        # Default to current month
        if not year or not month:
            now = datetime.utcnow()
            year = now.year
            month = now.month

        # Calculate period boundaries
        period_start = datetime(year, month, 1)
        if month == 12:
            period_end = datetime(year + 1, 1, 1)
        else:
            period_end = datetime(year, month + 1, 1)

        logger.info(
            f"Calculating costs for workspace {workspace_id} "
            f"for period {period_start} to {period_end}"
        )

        # Get all executions in period
        executions_result = await db.execute(
            select(AgentExecution).where(
                and_(
                    AgentExecution.workspace_id == uuid.UUID(workspace_id),
                    AgentExecution.created_at >= period_start,
                    AgentExecution.created_at < period_end
                )
            )
        )
        executions = executions_result.scalars().all()

        # Calculate LLM costs
        total_tokens = 0
        llm_cost = Decimal("0.00")

        for execution in executions:
            if execution.tokens_used:
                total_tokens += execution.tokens_used
                execution_cost = await self.calculate_execution_cost(
                    execution.tokens_used,
                    model="gpt-4"  # TODO: Get from execution metadata
                )
                llm_cost += execution_cost

        # Execution costs
        execution_count = len(executions)
        execution_cost = Decimal(execution_count) * self.pricing["executions"]

        # Storage costs (simplified - based on schema size)
        storage_cost = await self._calculate_storage_cost(db, workspace_id)

        # API call costs
        api_cost = await self._calculate_api_cost(
            db, workspace_id, period_start, period_end
        )

        # Total
        total_cost = llm_cost + execution_cost + storage_cost + api_cost

        return {
            "workspace_id": workspace_id,
            "period": {
                "year": year,
                "month": month,
                "start": period_start.isoformat(),
                "end": period_end.isoformat()
            },
            "breakdown": {
                "llm_tokens": {
                    "tokens": total_tokens,
                    "cost": float(llm_cost)
                },
                "executions": {
                    "count": execution_count,
                    "cost": float(execution_cost)
                },
                "storage": {
                    "cost": float(storage_cost)
                },
                "api_calls": {
                    "cost": float(api_cost)
                }
            },
            "total_cost": float(total_cost),
            "currency": "USD"
        }

    async def _calculate_storage_cost(
        self,
        db: AsyncSession,
        workspace_id: str
    ) -> Decimal:
        """
        Calculate storage cost for a workspace.

        Simplified: Based on schema metadata size.
        Production: Would track actual data storage.
        """
        try:
            workspace_result = await db.execute(
                select(Workspace).where(Workspace.id == uuid.UUID(workspace_id))
            )
            workspace = workspace_result.scalar_one_or_none()

            if not workspace or not workspace.schema_metadata:
                return Decimal("0.00")

            # Estimate storage in GB (very rough)
            # In production, track actual DB size
            estimated_gb = Decimal("0.1")  # Default 0.1 GB

            return estimated_gb * self.pricing["storage"]

        except Exception as e:
            logger.error(f"Failed to calculate storage cost: {e}")
            return Decimal("0.00")

    async def _calculate_api_cost(
        self,
        db: AsyncSession,
        workspace_id: str,
        period_start: datetime,
        period_end: datetime
    ) -> Decimal:
        """
        Calculate API call costs for period.
        """
        try:
            # Count API calls from usage metrics
            api_calls_result = await db.execute(
                select(func.sum(UsageMetric.value)).where(
                    and_(
                        UsageMetric.workspace_id == uuid.UUID(workspace_id),
                        UsageMetric.metric_type == "api_calls",
                        UsageMetric.period_start >= period_start,
                        UsageMetric.period_end <= period_end
                    )
                )
            )

            api_calls = api_calls_result.scalar() or 0

            return Decimal(api_calls) * self.pricing["api_calls"]

        except Exception as e:
            logger.error(f"Failed to calculate API cost: {e}")
            return Decimal("0.00")

    async def calculate_custom_period_cost(
        self,
        db: AsyncSession,
        workspace_id: str,
        start_date: datetime,
        end_date: datetime
    ) -> Dict[str, Any]:
        """
        Calculate cost for custom date range.

        Args:
            db: Database session
            workspace_id: Workspace UUID
            start_date: Period start
            end_date: Period end

        Returns:
            Cost breakdown dict
        """
        logger.info(
            f"Calculating costs for workspace {workspace_id} "
            f"for custom period {start_date} to {end_date}"
        )

        # Get executions
        executions_result = await db.execute(
            select(AgentExecution).where(
                and_(
                    AgentExecution.workspace_id == uuid.UUID(workspace_id),
                    AgentExecution.created_at >= start_date,
                    AgentExecution.created_at < end_date
                )
            )
        )
        executions = executions_result.scalars().all()

        # Calculate costs
        total_tokens = 0
        llm_cost = Decimal("0.00")

        for execution in executions:
            if execution.tokens_used:
                total_tokens += execution.tokens_used
                execution_cost = await self.calculate_execution_cost(
                    execution.tokens_used
                )
                llm_cost += execution_cost

        execution_count = len(executions)
        execution_cost = Decimal(execution_count) * self.pricing["executions"]

        # Prorate storage cost based on days
        days_in_period = (end_date - start_date).days
        storage_monthly = await self._calculate_storage_cost(db, workspace_id)
        storage_cost = storage_monthly * Decimal(days_in_period) / Decimal(30)

        # API costs
        api_cost = await self._calculate_api_cost(
            db, workspace_id, start_date, end_date
        )

        total_cost = llm_cost + execution_cost + storage_cost + api_cost

        return {
            "workspace_id": workspace_id,
            "period": {
                "start": start_date.isoformat(),
                "end": end_date.isoformat(),
                "days": days_in_period
            },
            "breakdown": {
                "llm_tokens": {
                    "tokens": total_tokens,
                    "cost": float(llm_cost)
                },
                "executions": {
                    "count": execution_count,
                    "cost": float(execution_cost)
                },
                "storage": {
                    "cost": float(storage_cost)
                },
                "api_calls": {
                    "cost": float(api_cost)
                }
            },
            "total_cost": float(total_cost),
            "currency": "USD"
        }

    async def project_monthly_cost(
        self,
        db: AsyncSession,
        workspace_id: str
    ) -> Dict[str, Any]:
        """
        Project end-of-month cost based on current usage trend.

        Args:
            db: Database session
            workspace_id: Workspace UUID

        Returns:
            Projected cost dict
        """
        now = datetime.utcnow()
        month_start = datetime(now.year, now.month, 1)
        days_elapsed = (now - month_start).days + 1

        # Get current month's cost so far
        current_cost = await self.calculate_custom_period_cost(
            db, workspace_id, month_start, now
        )

        # Calculate days in month
        if now.month == 12:
            next_month = datetime(now.year + 1, 1, 1)
        else:
            next_month = datetime(now.year, now.month + 1, 1)

        days_in_month = (next_month - month_start).days

        # Project based on daily average
        daily_average = Decimal(current_cost["total_cost"]) / Decimal(days_elapsed)
        projected_total = daily_average * Decimal(days_in_month)

        return {
            "workspace_id": workspace_id,
            "current_month": {
                "year": now.year,
                "month": now.month
            },
            "days_elapsed": days_elapsed,
            "days_in_month": days_in_month,
            "cost_to_date": current_cost["total_cost"],
            "daily_average": float(daily_average),
            "projected_total": float(projected_total),
            "currency": "USD"
        }

    def get_pricing_info(self) -> Dict[str, Any]:
        """
        Get current pricing information.

        Returns:
            Pricing dict
        """
        return {
            "models": {
                model: {
                    "input_per_1k_tokens": float(prices["input"]),
                    "output_per_1k_tokens": float(prices["output"])
                }
                for model, prices in self.pricing.items()
                if isinstance(prices, dict)
            },
            "executions": float(self.pricing["executions"]),
            "storage_per_gb_month": float(self.pricing["storage"]),
            "api_calls": float(self.pricing["api_calls"]),
            "currency": "USD"
        }


# Global instance
cost_calculator_service = CostCalculatorService()
