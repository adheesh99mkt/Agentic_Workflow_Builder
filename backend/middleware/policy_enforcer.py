"""
Policy Enforcer Middleware
Intercepts requests and enforces runtime policies.

Features:
- Pre-request policy checks
- Automatic policy enforcement
- Policy violation logging
- Graceful error responses
"""

import logging
from typing import Callable, Optional
from fastapi import Request, HTTPException, status
from starlette.middleware.base import BaseHTTPMiddleware

from backend.database import get_db
from backend.services.shared.policy_engine import policy_engine_service, PolicyResult
from backend.models import User, Workspace

logger = logging.getLogger(__name__)


class PolicyEnforcerMiddleware(BaseHTTPMiddleware):
    """
    Middleware to enforce policies on incoming requests.
    """

    # Paths that bypass policy enforcement
    BYPASS_PATHS = [
        "/health",
        "/docs",
        "/redoc",
        "/openapi.json",
        "/api/v1/auth",
        "/api/v1/onboarding"
    ]

    # Resource mapping for different endpoints
    RESOURCE_MAP = {
        "/api/v1/executions": "executions",
        "/api/v1/agents": "agents",
        "/api/v1/sessions": "sessions",
        "/api/v1/builders": "builders"
    }

    async def dispatch(self, request: Request, call_next: Callable):
        """
        Process request and enforce policies.

        Args:
            request: FastAPI request
            call_next: Next middleware/route handler

        Returns:
            Response or policy rejection
        """
        # Skip policy enforcement for certain paths
        if self._should_bypass(request.path):
            return await call_next(request)

        # Skip for GET requests (read-only operations)
        if request.method == "GET":
            return await call_next(request)

        # Get workspace from request context (if available)
        workspace_id = await self._get_workspace_id(request)

        if not workspace_id:
            # No workspace context, skip policy enforcement
            return await call_next(request)

        # Determine resource from path
        resource = self._get_resource_from_path(request.path)

        if not resource:
            # Unknown resource, skip enforcement
            return await call_next(request)

        # Build context for policy evaluation
        context = await self._build_context(request)

        # Check policies
        async for db in get_db():
            try:
                policy_result = await policy_engine.check(
                    db, workspace_id, resource, context
                )

                if not policy_result.allowed:
                    logger.warning(
                        f"Policy violation: workspace={workspace_id}, "
                        f"resource={resource}, reason={policy_result.reason}"
                    )

                    # Return policy rejection response
                    raise HTTPException(
                        status_code=status.HTTP_429_TOO_MANY_REQUESTS
                        if "rate limit" in policy_result.reason.lower()
                        else status.HTTP_403_FORBIDDEN,
                        detail={
                            "error": "Policy Violation",
                            "reason": policy_result.reason,
                            "action": policy_result.action,
                            "metadata": policy_result.metadata
                        }
                    )

            except HTTPException:
                raise
            except Exception as e:
                logger.error(f"Policy enforcement error: {e}")
                # Fail open - allow request to proceed
                pass
            finally:
                await db.close()
        # Policy check passed, proceed with request
        return await call_next(request)

    def _should_bypass(self, path: str) -> bool:
        """Check if path should bypass policy enforcement."""
        for bypass_path in self.BYPASS_PATHS:
            if path.startswith(bypass_path):
                return True
        return False

    def _get_resource_from_path(self, path: str) -> Optional[str]:
        """
        Extract resource type from request path.

        Args:
            path: Request path

        Returns:
            Resource name or None
        """
        for path_prefix, resource in self.RESOURCE_MAP.items():
            if path.startswith(path_prefix):
                return resource
        return None

    async def _get_workspace_id(self, request: Request) -> Optional[str]:
        """
        Extract workspace ID from request context.

        Args:
            request: FastAPI request

        Returns:
            Workspace ID or None
        """
        try:
            # Workspace ID should be set by workspace middleware
            # Check request state
            if hasattr(request.state, "workspace_id"):
                return str(request.state.workspace_id)

            # Fallback: extract from user context
            if hasattr(request.state, "user"):
                user = request.state.user
                if hasattr(user, "workspace_id"):
                    return str(user.workspace_id)

            return None

        except Exception as e:
            logger.debug(f"Failed to extract workspace ID: {e}")
            return None

    async def _build_context(self, request: Request) -> dict:
        """
        Build context for policy evaluation.

        Args:
            request: FastAPI request

        Returns:
            Context dict
        """
        context = {
            "method": request.method,
            "path": request.path
        }

        # Add builder type if present in request body
        try:
            if request.method == "POST" and hasattr(request, "_body"):
                # Note: This is a simplified example
                # In production, you'd need to properly parse the request body
                pass
        except Exception:
            pass

        return context
