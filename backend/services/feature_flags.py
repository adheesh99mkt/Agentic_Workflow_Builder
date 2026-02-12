"""
Feature Flags Service
Per-tenant feature flags for tiered pricing and gradual rollout.

Features:
- Tier-based feature access (free, trial, pro, enterprise)
- Feature toggle management
- Runtime feature checks
- Configuration per tenant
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
from models import FeatureFlag, Tenant

logger = logging.getLogger(__name__)


class FeatureFlagsService:
    """
    Service for managing and checking feature flags per tenant.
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
        tenant_id: str,
        feature_key: str,
        default: bool = False
    ) -> bool:
        """
        Check if a feature is enabled for a tenant.

        Args:
            db: Database session
            tenant_id: Tenant UUID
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
                        FeatureFlag.tenant_id == uuid.UUID(tenant_id),
                        FeatureFlag.feature_key == feature_key
                    )
                )
            )
            flag = result.scalar_one_or_none()

            if flag:
                return flag.is_enabled

            # Fallback to plan-based features
            tenant_result = await db.execute(
                select(Tenant).where(Tenant.id == uuid.UUID(tenant_id))
            )
            tenant = tenant_result.scalar_one_or_none()

            if tenant:
                plan_features = self.PLAN_FEATURES.get(
                    tenant.plan_type, []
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
        tenant_id: str,
        feature_key: str,
        is_enabled: bool,
        config: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Set or update a feature flag for a tenant.

        Args:
            db: Database session
            tenant_id: Tenant UUID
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
                        FeatureFlag.tenant_id == uuid.UUID(tenant_id),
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
                    f"for tenant {tenant_id}"
                )
                return str(existing.id)

            else:
                # Create new
                flag = FeatureFlag(
                    id=uuid.uuid4(),
                    tenant_id=uuid.UUID(tenant_id),
                    feature_key=feature_key,
                    is_enabled=is_enabled,
                    config=config or {}
                )
                db.add(flag)
                await db.commit()
                await db.refresh(flag)

                logger.info(
                    f"Created feature flag: {feature_key} = {is_enabled} "
                    f"for tenant {tenant_id}"
                )
                return str(flag.id)

        except Exception as e:
            logger.error(f"Failed to set feature flag: {e}")
            await db.rollback()
            return ""

    async def get_all_features(
        self,
        db: AsyncSession,
        tenant_id: str
    ) -> Dict[str, bool]:
        """
        Get all feature flags for a tenant.

        Args:
            db: Database session
            tenant_id: Tenant UUID

        Returns:
            Dict of feature_key -> enabled status
        """
        try:
            # Get explicit flags
            result = await db.execute(
                select(FeatureFlag).where(
                    FeatureFlag.tenant_id == uuid.UUID(tenant_id)
                )
            )
            flags = result.scalars().all()

            features = {
                flag.feature_key: flag.is_enabled
                for flag in flags
            }

            # Add plan-based features
            tenant_result = await db.execute(
                select(Tenant).where(Tenant.id == uuid.UUID(tenant_id))
            )
            tenant = tenant_result.scalar_one_or_none()

            if tenant:
                plan_features = self.PLAN_FEATURES.get(
                    tenant.plan_type, []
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
        tenant_id: str,
        feature_key: str
    ) -> Optional[Dict[str, Any]]:
        """
        Get feature configuration for a tenant.

        Args:
            db: Database session
            tenant_id: Tenant UUID
            feature_key: Feature identifier

        Returns:
            Feature config dict or None
        """
        try:
            result = await db.execute(
                select(FeatureFlag).where(
                    and_(
                        FeatureFlag.tenant_id == uuid.UUID(tenant_id),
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
        tenant_id: str,
        feature_keys: List[str]
    ) -> int:
        """
        Enable multiple features for a tenant.

        Args:
            db: Database session
            tenant_id: Tenant UUID
            feature_keys: List of feature identifiers

        Returns:
            Number of features enabled
        """
        try:
            enabled_count = 0

            for feature_key in feature_keys:
                await self.set_feature(
                    db, tenant_id, feature_key, True
                )
                enabled_count += 1

            logger.info(
                f"Bulk enabled {enabled_count} features for tenant {tenant_id}"
            )
            return enabled_count

        except Exception as e:
            logger.error(f"Failed to bulk enable features: {e}")
            return 0

    async def upgrade_tenant_plan(
        self,
        db: AsyncSession,
        tenant_id: str,
        new_plan_type: str
    ):
        """
        Upgrade tenant plan and enable associated features.

        Args:
            db: Database session
            tenant_id: Tenant UUID
            new_plan_type: New plan type
        """
        try:
            # Update tenant plan
            tenant_result = await db.execute(
                select(Tenant).where(Tenant.id == uuid.UUID(tenant_id))
            )
            tenant = tenant_result.scalar_one_or_none()

            if not tenant:
                logger.error(f"Tenant {tenant_id} not found")
                return

            old_plan = tenant.plan_type
            tenant.plan_type = new_plan_type
            await db.commit()

            logger.info(
                f"Upgraded tenant {tenant_id} from {old_plan} to {new_plan_type}"
            )

            # Get new plan features
            new_features = self.get_features_for_plan(new_plan_type)

            # Enable new features
            await self.bulk_enable_features(
                db, tenant_id, new_features
            )

        except Exception as e:
            logger.error(f"Failed to upgrade tenant plan: {e}")
            await db.rollback()


# Global instance
feature_flags_service = FeatureFlagsService()
