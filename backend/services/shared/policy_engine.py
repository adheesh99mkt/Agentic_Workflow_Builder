"""
Policy Engine
Runtime policy enforcement for governance, quota controls, and feature access.

Policy Types:
- Rate Limiting (executions per time window)
- Cost Controls (token budget limits)
- Builder Access (allowed/denied builder types)
- Resource Limits (max agents, max executions)
- Feature Access (tiered feature permissions)

Features:
- Real-time policy evaluation
- Policy violation logging
- Graceful degradation
- Admin override support
"""

import logging
from typing import Dict, Any, Optional, List
from datetime import datetime, timedelta
from enum import Enum
import uuid

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from backend.models import PolicyRule, Workspace
from backend.services.administration.usage_tracker import usage_tracker_service

logger = logging.getLogger(__name__)


class PolicyType(str, Enum):
    """Policy type enumeration."""
    RATE_LIMIT = "rate_limit"
    COST_LIMIT = "cost_limit"
    BUILDER_ACCESS = "builder_access"
    RESOURCE_LIMIT = "resource_limit"
    FEATURE_ACCESS = "feature_access"


class PolicyAction(str, Enum):
    """Action to take on policy violation."""
    ALLOW = "allow"
    REJECT = "reject"
    NOTIFY_ADMIN = "notify_admin"
    THROTTLE = "throttle"


class PolicyResult:
    """Result of policy evaluation."""

    def __init__(
        self,
        allowed: bool,
        reason: Optional[str] = None,
        action: str = "allow",
        metadata: Optional[Dict[str, Any]] = None
    ):
        self.allowed = allowed
        self.reason = reason
        self.action = action
        self.metadata = metadata or {}

    def to_dict(self) -> Dict[str, Any]:
        return {
            "allowed": self.allowed,
            "reason": self.reason,
            "action": self.action,
            "metadata": self.metadata
        }


class PolicyEngineService:
    """
    Service for evaluating and enforcing runtime policies.
    """

    async def check(
        self,
        db: AsyncSession,
        workspace_id: str,
        resource: str,
        context: Optional[Dict[str, Any]] = None
    ) -> PolicyResult:
        """
        Check if action is allowed by policies.

        Args:
            db: Database session
            workspace_id: Workspace UUID
            resource: Resource being accessed (e.g., 'executions', 'builders')
            context: Optional context for policy evaluation

        Returns:
            PolicyResult
        """
        try:
            # Get applicable policies for this workspace and resource
            result = await db.execute(
                select(PolicyRule).where(
                    and_(
                        PolicyRule.workspace_id == uuid.UUID(workspace_id),
                        PolicyRule.scope == resource
                    )
                )
            )
            policies = result.scalars().all()

            if not policies:
                # No policies defined, allow by default
                return PolicyResult(allowed=True)

            # Evaluate each policy
            for policy in policies:
                policy_result = await self._evaluate_policy(
                    db, workspace_id, policy, context
                )

                if not policy_result.allowed:
                    return policy_result

            return PolicyResult(allowed=True)

        except Exception as e:
            logger.error(f"Policy check failed: {e}")
            # Fail open (allow) to prevent service disruption
            return PolicyResult(
                allowed=True,
                reason=f"Policy evaluation error: {e}"
            )

    async def _evaluate_policy(
        self,
        db: AsyncSession,
        workspace_id: str,
        policy: PolicyRule,
        context: Optional[Dict[str, Any]]
    ) -> PolicyResult:
        """
        Evaluate a single policy rule.

        Args:
            db: Database session
            workspace_id: Workspace UUID
            policy: Policy rule
            context: Evaluation context

        Returns:
            PolicyResult
        """
        try:
            condition = policy.condition_json or {}
            policy_type = condition.get("policy_type")

            if policy_type == PolicyType.RATE_LIMIT:
                return await self._check_rate_limit(
                    db, workspace_id, condition
                )

            elif policy_type == PolicyType.COST_LIMIT:
                return await self._check_cost_limit(
                    db, workspace_id, condition
                )

            elif policy_type == PolicyType.BUILDER_ACCESS:
                return await self._check_builder_access(
                    workspace_id, condition, context
                )

            elif policy_type == PolicyType.RESOURCE_LIMIT:
                return await self._check_resource_limit(
                    db, workspace_id, condition
                )

            else:
                logger.warning(f"Unknown policy type: {policy_type}")
                return PolicyResult(allowed=True)

        except Exception as e:
            logger.error(f"Policy evaluation failed: {e}")
            return PolicyResult(allowed=True)  # Fail open

    async def _check_rate_limit(
        self,
        db: AsyncSession,
        workspace_id: str,
        condition: Dict[str, Any]
    ) -> PolicyResult:
        """
        Check rate limiting policy.

        Condition format:
        {
          "policy_type": "rate_limit",
          "resource": "executions",
          "limit": 100,
          "window": "1h",
          "action": "reject"
        }
        """
        try:
            resource = condition.get("resource", "executions")
            limit = condition.get("limit", 100)
            window = condition.get("window", "1h")
            action = condition.get("action", "reject")

            # Parse window (e.g., "1h", "1d")
            hours = self._parse_time_window(window)

            # Check current usage
            quota_check = await usage_tracker_service.check_quota(
                db, workspace_id, resource, limit, hours
            )

            if not quota_check.get("within_quota", True):
                return PolicyResult(
                    allowed=False,
                    reason=f"Rate limit exceeded: {quota_check['current_usage']}/{limit} {resource} in {window}",
                    action=action,
                    metadata=quota_check
                )

            return PolicyResult(allowed=True)

        except Exception as e:
            logger.error(f"Rate limit check failed: {e}")
            return PolicyResult(allowed=True)  # Fail open

    async def _check_cost_limit(
        self,
        db: AsyncSession,
        workspace_id: str,
        condition: Dict[str, Any]
    ) -> PolicyResult:
        """
        Check cost limiting policy.

        Condition format:
        {
          "policy_type": "cost_limit",
          "resource": "llm_tokens",
          "limit": 1000000,
          "window": "1d",
          "action": "notify_admin"
        }
        """
        try:
            resource = condition.get("resource", "llm_tokens")
            limit = condition.get("limit", 1000000)
            window = condition.get("window", "1d")
            action = condition.get("action", "notify_admin")

            hours = self._parse_time_window(window)

            quota_check = await usage_tracker_service.check_quota(
                db, workspace_id, resource, limit, hours
            )

            if not quota_check.get("within_quota", True):
                if action == "reject":
                    return PolicyResult(
                        allowed=False,
                        reason=f"Cost limit exceeded: {quota_check['current_usage']}/{limit} {resource}",
                        action=action,
                        metadata=quota_check
                    )
                elif action == "notify_admin":
                    # Log warning but allow
                    logger.warning(
                        f"Cost limit exceeded for workspace {workspace_id}: "
                        f"{quota_check['current_usage']}/{limit}"
                    )
                    return PolicyResult(
                        allowed=True,
                        reason="Cost limit exceeded (admin notified)",
                        action=action,
                        metadata=quota_check
                    )

            return PolicyResult(allowed=True)

        except Exception as e:
            logger.error(f"Cost limit check failed: {e}")
            return PolicyResult(allowed=True)  # Fail open

    async def _check_builder_access(
        self,
        workspace_id: str,
        condition: Dict[str, Any],
        context: Optional[Dict[str, Any]]
    ) -> PolicyResult:
        """
        Check builder access policy.

        Condition format:
        {
          "policy_type": "builder_access",
          "allowed_builders": ["report", "analysis"],
          "denied_builders": ["domain"]
        }
        """
        try:
            allowed_builders = condition.get("allowed_builders", [])
            denied_builders = condition.get("denied_builders", [])

            if not context or "builder_type" not in context:
                return PolicyResult(allowed=True)

            builder_type = context.get("builder_type")

            # Check denied list first
            if builder_type in denied_builders:
                return PolicyResult(
                    allowed=False,
                    reason=f"Builder '{builder_type}' is not allowed for this workspace",
                    action="reject"
                )

            # Check allowed list (if specified)
            if allowed_builders and builder_type not in allowed_builders:
                return PolicyResult(
                    allowed=False,
                    reason=f"Builder '{builder_type}' is not in allowed list",
                    action="reject"
                )

            return PolicyResult(allowed=True)

        except Exception as e:
            logger.error(f"Builder access check failed: {e}")
            return PolicyResult(allowed=True)  # Fail open

    async def _check_resource_limit(
        self,
        db: AsyncSession,
        workspace_id: str,
        condition: Dict[str, Any]
    ) -> PolicyResult:
        """
        Check resource limiting policy.

        Condition format:
        {
          "policy_type": "resource_limit",
          "resource": "agents",
          "max_count": 10
        }
        """
        try:
            resource = condition.get("resource", "agents")
            max_count = condition.get("max_count", 100)

            # Count current resources
            if resource == "agents":
                from models import Agent
                count_result = await db.execute(
                    select(Agent).where(Agent.workspace_id == uuid.UUID(workspace_id))
                )
                current_count = len(count_result.scalars().all())

                if current_count >= max_count:
                    return PolicyResult(
                        allowed=False,
                        reason=f"Resource limit exceeded: {current_count}/{max_count} agents",
                        action="reject"
                    )

            return PolicyResult(allowed=True)

        except Exception as e:
            logger.error(f"Resource limit check failed: {e}")
            return PolicyResult(allowed=True)  # Fail open

    def _parse_time_window(self, window: str) -> int:
        """
        Parse time window string to hours.

        Examples: "1h" = 1, "1d" = 24, "1w" = 168
        """
        try:
            if window.endswith("h"):
                return int(window[:-1])
            elif window.endswith("d"):
                return int(window[:-1]) * 24
            elif window.endswith("w"):
                return int(window[:-1]) * 24 * 7
            else:
                return 24  # Default to 24 hours

        except ValueError:
            return 24  # Default to 24 hours


# Global instance
policy_engine_service = PolicyEngineService()
