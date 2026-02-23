"""
Permission Service - Centralized RBAC with optional Redis cache.

Key: perm:{workspace_role_id}
Value: ["agent.read", "agent.create", ...]
TTL: 10 minutes
Invalidate on: RolePermissionMenuMapping or WorkspaceRole updates
"""

import json
import logging
from typing import List, Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.config import settings
from backend.models import (
    User,
    WorkspaceRole,
    MasterRole,
    MasterPermissionMenu,
    RolePermissionMenuMapping,
)

logger = logging.getLogger(__name__)

CACHE_KEY_PREFIX = "perm:"
CACHE_TTL_SECONDS = 600  # 10 minutes

# Hardcoded role->permission mapping used as ultimate fallback when the DB has no
# RolePermissionMenuMapping entries (e.g. fresh install or partial seed).
# Must stay in sync with backend/scripts/seed.py ROLE_PERMISSIONS.
_HARDCODED_ROLE_PERMISSIONS: dict[str, list[str]] = {
    "consumer_admin": [
        "view_dashboard", "view_studio", "view_agents", "create_agent", "update_agent",
        "delete_agent", "execute_agent", "view_templates", "manage_templates",
        "clone_template", "view_developer", "view_db_config", "manage_db_config",
        "view_db_schema", "analyze_schema", "view_api_key", "manage_api_key",
        "view_administration", "view_workspaces", "manage_workspaces", "view_users",
        "manage_users", "manage_user_permissions", "invite_workspace_admin",
        "invite_workspace_user", "view_profile", "manage_theme",
        "view_settings", "manage_account", "manage_security", "manage_notifications",
        "manage_preferences",
    ],
    "workspace_admin": [
        "view_dashboard", "view_studio", "view_agents", "create_agent", "update_agent",
        "delete_agent", "execute_agent", "view_templates", "manage_templates",
        "clone_template", "view_developer", "view_db_config", "manage_db_config",
        "view_db_schema", "analyze_schema", "view_api_key", "manage_api_key",
        "view_administration", "view_workspaces", "manage_workspaces", "view_users",
        "manage_users", "manage_user_permissions", "invite_workspace_user",
        "view_profile", "manage_theme",
        "view_settings", "manage_account", "manage_security", "manage_notifications",
        "manage_preferences",
    ],
    "workspace_user": [
        "view_dashboard", "view_studio", "view_agents", "execute_agent",
        "view_templates", "clone_template", "view_developer", "view_db_config",
        "view_db_schema", "view_api_key", "view_profile",
        "view_settings", "manage_account", "manage_security", "manage_notifications",
        "manage_preferences",
    ],
}


class PermissionService:
    """Centralized RBAC with optional Redis cache."""
    
    def __init__(self):
        self.cache_key_prefix = "perm:"
        self.cache_ttl_seconds = 600  # 10 minutes
    
    async def get_permissions_for_workspace_role(
        self,
        db: AsyncSession,
        workspace_role_id: UUID,
    ) -> List[str]:
        """
        Get permission codes (resource.action) for a workspace_role.
        Uses Redis cache if available, falls back to DB.
        Returns ["*"] for platform_admin.
        """
        cache_key = f"{self.cache_key_prefix}{workspace_role_id}"

        # Try Redis first
        if settings.redis_url:
            try:
                import redis.asyncio as redis
                r = redis.from_url(settings.redis_url, decode_responses=True)
                cached = await r.get(cache_key)
                await r.aclose()
                if cached:
                    perms = json.loads(cached)
                    return perms
            except Exception as e:
                logger.debug(f"Redis cache miss for {cache_key}: {e}")

        # DB fallback
        perms = await self._fetch_permissions_from_db(db, workspace_role_id)

        # Cache in Redis
        if settings.redis_url and perms:
            try:
                import redis.asyncio as redis
                r = redis.from_url(settings.redis_url, decode_responses=True)
                await r.setex(cache_key, self.cache_ttl_seconds, json.dumps(perms))
                await r.aclose()
            except Exception as e:
                logger.debug(f"Redis cache set failed: {e}")

        return perms

    async def _fetch_permissions_from_db(
        self,
        db: AsyncSession,
        workspace_role_id: UUID,
    ) -> List[str]:
        """Fetch permissions from DB. Returns codes when available, else names."""
        try:
            stmt = (
                select(WorkspaceRole)
                .where(WorkspaceRole.id == workspace_role_id)
            )
            result = await db.execute(stmt)
            wr = result.scalar_one_or_none()
            if not wr:
                return []

            # Platform admin has all
            if wr.master_role_id:
                mr_stmt = select(MasterRole).where(MasterRole.id == wr.master_role_id)
                mr_result = await db.execute(mr_stmt)
                mr = mr_result.scalar_one_or_none()
                if mr and mr.name == "platform_admin":
                    return ["*"]

            # Get permissions directly mapped to this workspace role
            stmt = (
                select(MasterPermissionMenu)
                .join(RolePermissionMenuMapping)
                .where(RolePermissionMenuMapping.workspace_role_id == workspace_role_id)
            )
            result = await db.execute(stmt)
            perms = result.scalars().all()
            if perms:
                return [p.code or p.name for p in perms]

            # Fallback 1: look up any other workspace role with the same master_role_id
            # that has mappings (i.e., the seeded platform roles).
            if wr.master_role_id:
                fallback_stmt = (
                    select(MasterPermissionMenu)
                    .join(RolePermissionMenuMapping,
                          MasterPermissionMenu.id == RolePermissionMenuMapping.permission_id)
                    .join(WorkspaceRole,
                          WorkspaceRole.id == RolePermissionMenuMapping.workspace_role_id)
                    .where(WorkspaceRole.master_role_id == wr.master_role_id)
                    .distinct()
                )
                fallback_result = await db.execute(fallback_stmt)
                fallback_perms = fallback_result.scalars().all()
                if fallback_perms:
                    logger.debug(
                        f"Using master-role DB fallback for workspace_role {workspace_role_id}"
                    )
                    return [p.code or p.name for p in fallback_perms]

            # Fallback 2: hardcoded map — used when the DB has no permission mappings at
            # all (fresh install, partial seed, or pre-fix accounts).
            if wr.master_role_id:
                mr_stmt = select(MasterRole).where(MasterRole.id == wr.master_role_id)
                mr_result = await db.execute(mr_stmt)
                mr = mr_result.scalar_one_or_none()
                if mr:
                    hardcoded = _HARDCODED_ROLE_PERMISSIONS.get(mr.name)
                    if hardcoded:
                        logger.warning(
                            f"No DB permission mappings found for role '{mr.name}'. "
                            f"Using hardcoded fallback for workspace_role {workspace_role_id}. "
                            f"Run seed_db() or re-signup to persist mappings."
                        )
                        return hardcoded

            return []

        except Exception as e:
            logger.error(f"Error fetching permissions for workspace_role {workspace_role_id}: {e}")
            return []

    async def get_permissions_for_user(
        self,
        db: AsyncSession,
        keycloak_id: str,
    ) -> List[str]:
        """Get permission codes for user by keycloak_id."""
        try:
            stmt = select(User).where(User.keycloak_id == keycloak_id)
            result = await db.execute(stmt)
            user = result.scalar_one_or_none()
            if not user:
                return []
            return await self.get_permissions_for_workspace_role(db, user.workspace_role_id)
        except Exception as e:
            logger.error(f"Error fetching permissions for user {keycloak_id}: {e}")
            return []

    def has_permission(self, permissions: List[str], required: str) -> bool:
        """Check if required permission (code or name) is in permissions."""
        if "*" in permissions:
            return True
        return required in permissions

    async def invalidate_permission_cache(self, workspace_role_id: UUID) -> None:
        """Invalidate Redis cache for a workspace_role (call after mapping/role updates)."""
        if not settings.redis_url:
            return
        try:
            import redis.asyncio as redis
            r = redis.from_url(settings.redis_url, decode_responses=True)
            await r.delete(f"{self.cache_key_prefix}{workspace_role_id}")
            await r.aclose()
        except Exception as e:
            logger.warning(f"Failed to invalidate permission cache: {e}")


# Global instance
permission_service = PermissionService()
