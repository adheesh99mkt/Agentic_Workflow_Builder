"""
Feature Flags Service
Per-workspace feature flags for tiered pricing and gradual rollout.

Features:
- Tier-based feature access (free, trial, pro, enterprise)
- Feature toggle management
- Runtime feature checks
- Configuration per workspace
- A/B testing support

Common Feature Flags:
- mcp_integration: Enable MCP memory and learning
- advanced_analytics: Advanced analysis builder features
- domain_templates: Access to domain expert templates
- api_access: Programmatic API access
- webhooks: Webhook integrations
- custom_connectors: Custom database connector support
- semantic_caching: Semantic blueprint caching
- unlimited_executions: Remove execution limits
"""

import logging
from typing import Dict, Any, Optional, List
import uuid

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from backend.models import FeatureFlag, Workspace

logger = logging.getLogger(__name__)


class FeatureFlagsService:
    """
    Service for managing and checking feature flags per workspace.
    """

    # Default feature sets by plan type
    PLAN_FEATURES = {
        "free": [
            "basic_reporting",
            "schema_scanning"
        ],
        "trial": [
            "basic_reporting",
            "basic_analytics",
            "schema_scanning",
            "domain_templates",
            "webhooks"
        ],
        "pro": [
            "basic_reporting",
            "basic_analytics",
            "advanced_analytics",
            "schema_scanning",
            "domain_templates",
            "webhooks",
            "api_access",
            "mcp_integration",
            "semantic_caching"
        ],
        "enterprise": [
            "basic_reporting",
            "basic_analytics",
            "advanced_analytics",
            "schema_scanning",
            "domain_templates",
            "webhooks",
            "api_access",
            "mcp_integration",
            "semantic_caching",
            "custom_connectors",
            "unlimited_executions",
            "priority_support",
            "sso",
            "audit_logs"
        ]
    }

    async def is_enabled(
        self,
        db: AsyncSession,
        workspace_id: str,
        feature_key: str,
        default: bool = False
    ) -> bool:
        """
        Check if a feature is enabled for a workspace.

        Args:
            db: Database session
            workspace_id: Workspace UUID
            feature_key: Feature identifier
            default: Default value if not configured

        Returns:
            True if feature is enabled
        """
        try:
            # Check explicit feature flag first
            result = await db.execute(
                select(FeatureFlag).where(
                    and_(
                        FeatureFlag.workspace_id == uuid.UUID(workspace_id),
                        FeatureFlag.feature_key == feature_key
                    )
                )
            )
            flag = result.scalar_one_or_none()

            if flag:
                return flag.is_enabled

            # Fallback to plan-based features
            workspace_result = await db.execute(
                select(Workspace).where(Workspace.id == uuid.UUID(workspace_id))
            )
            workspace = workspace_result.scalar_one_or_none()

            if workspace:
                plan_features = self.PLAN_FEATURES.get(
                    workspace.plan_type, []
                )
                if feature_key in plan_features:
                    return True

            return default

        except Exception as e:
            logger.error(f"Failed to check feature flag: {e}")
            return default

    async def set_feature(
        self,
        db: AsyncSession,
        workspace_id: str,
        feature_key: str,
        is_enabled: bool,
        config: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Set or update a feature flag for a workspace.

        Args:
            db: Database session
            workspace_id: Workspace UUID
            feature_key: Feature identifier
            is_enabled: Whether feature is enabled
            config: Optional feature configuration

        Returns:
            Feature flag ID
        """
        try:
            # Check if flag exists
            result = await db.execute(
                select(FeatureFlag).where(
                    and_(
                        FeatureFlag.workspace_id == uuid.UUID(workspace_id),
                        FeatureFlag.feature_key == feature_key
                    )
                )
            )
            existing = result.scalar_one_or_none()

            if existing:
                # Update existing
                existing.is_enabled = is_enabled
                if config:
                    existing.config = config
                await db.commit()
                await db.refresh(existing)

                logger.info(
                    f"Updated feature flag: {feature_key} = {is_enabled} "
                    f"for workspace {workspace_id}"
                )
                return str(existing.id)

            else:
                # Create new
                flag = FeatureFlag(
                    id=uuid.uuid4(),
                    workspace_id=uuid.UUID(workspace_id),
                    feature_key=feature_key,
                    is_enabled=is_enabled,
                    config=config or {}
                )
                db.add(flag)
                await db.commit()
                await db.refresh(flag)

                logger.info(
                    f"Created feature flag: {feature_key} = {is_enabled} "
                    f"for workspace {workspace_id}"
                )
                return str(flag.id)

        except Exception as e:
            logger.error(f"Failed to set feature flag: {e}")
            await db.rollback()
            return ""

    async def get_all_features(
        self,
        db: AsyncSession,
        workspace_id: str
    ) -> Dict[str, bool]:
        """
        Get all feature flags for a workspace.

        Args:
            db: Database session
            workspace_id: Workspace UUID

        Returns:
            Dict of feature_key -> enabled status
        """
        try:
            # Get explicit flags
            result = await db.execute(
                select(FeatureFlag).where(
                    FeatureFlag.workspace_id == uuid.UUID(workspace_id)
                )
            )
            flags = result.scalars().all()

            features = {
                flag.feature_key: flag.is_enabled
                for flag in flags
            }

            # Add plan-based features
            workspace_result = await db.execute(
                select(Workspace).where(Workspace.id == uuid.UUID(workspace_id))
            )
            workspace = workspace_result.scalar_one_or_none()

            if workspace:
                plan_features = self.PLAN_FEATURES.get(
                    workspace.plan_type, []
                )
                for feature in plan_features:
                    if feature not in features:
                        features[feature] = True

            return features

        except Exception as e:
            logger.error(f"Failed to get all features: {e}")
            return {}

    async def get_feature_config(
        self,
        db: AsyncSession,
        workspace_id: str,
        feature_key: str
    ) -> Optional[Dict[str, Any]]:
        """
        Get feature configuration for a workspace.

        Args:
            db: Database session
            workspace_id: Workspace UUID
            feature_key: Feature identifier

        Returns:
            Feature config dict or None
        """
        try:
            result = await db.execute(
                select(FeatureFlag).where(
                    and_(
                        FeatureFlag.workspace_id == uuid.UUID(workspace_id),
                        FeatureFlag.feature_key == feature_key
                    )
                )
            )
            flag = result.scalar_one_or_none()

            if flag:
                return flag.config

            return None

        except Exception as e:
            logger.error(f"Failed to get feature config: {e}")
            return None

    def get_features_for_plan(self, plan_type: str) -> List[str]:
        """
        Get list of features included in a plan type.

        Args:
            plan_type: Plan type (free, trial, pro, enterprise)

        Returns:
            List of feature keys
        """
        return self.PLAN_FEATURES.get(plan_type, [])

    async def bulk_enable_features(
        self,
        db: AsyncSession,
        workspace_id: str,
        feature_keys: List[str]
    ) -> int:
        """
        Enable multiple features for a workspace.

        Args:
            db: Database session
            workspace_id: Workspace UUID
            feature_keys: List of feature identifiers

        Returns:
            Number of features enabled
        """
        try:
            enabled_count = 0

            for feature_key in feature_keys:
                await self.set_feature(
                    db, workspace_id, feature_key, True
                )
                enabled_count += 1

            logger.info(
                f"Bulk enabled {enabled_count} features for workspace {workspace_id}"
            )
            return enabled_count

        except Exception as e:
            logger.error(f"Failed to bulk enable features: {e}")
            return 0

    async def upgrade_workspace_plan(
        self,
        db: AsyncSession,
        workspace_id: str,
        new_plan_type: str
    ):
        """
        Upgrade workspace plan and enable associated features.

        Args:
            db: Database session
            workspace_id: Workspace UUID
            new_plan_type: New plan type
        """
        try:
            # Update workspace plan
            workspace_result = await db.execute(
                select(Workspace).where(Workspace.id == uuid.UUID(workspace_id))
            )
            workspace = workspace_result.scalar_one_or_none()

            if not workspace:
                logger.error(f"Workspace {workspace_id} not found")
                return

            old_plan = workspace.plan_type
            workspace.plan_type = new_plan_type
            await db.commit()

            logger.info(
                f"Upgraded workspace {workspace_id} from {old_plan} to {new_plan_type}"
            )

            # Get new plan features
            new_features = self.get_features_for_plan(new_plan_type)

            # Enable new features
            await self.bulk_enable_features(
                db, workspace_id, new_features
            )

        except Exception as e:
            logger.error(f"Failed to upgrade workspace plan: {e}")
            await db.rollback()


# Global instance
feature_flags_service = FeatureFlagsService()
