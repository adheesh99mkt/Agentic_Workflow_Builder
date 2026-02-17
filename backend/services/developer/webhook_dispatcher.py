"""
Webhook Dispatcher Service
Delivers webhook events to registered endpoints with retry logic and HMAC signatures.

Features:
- Event-driven integration for B2B customers
- HMAC signature verification
- Exponential backoff retry
- Dead letter queue for failed webhooks
- Event logging and analytics
"""

import logging
import hmac
import hashlib
import json
import asyncio
from typing import Dict, Any, List, Optional
from datetime import datetime
import httpx

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from backend.models import Webhook

logger = logging.getLogger(__name__)


class WebhookDispatcherService:
    """
    Service for dispatching webhook events to registered endpoints.
    """

    def __init__(self):
        self.default_timeout = 10  # seconds
        self.max_retries = 3
        self.retry_delays = [2, 5, 10]  # Exponential backoff delays in seconds

    async def dispatch_event(
        self,
        db: AsyncSession,
        workspace_id: str,
        event_type: str,
        payload: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Dispatch event to all registered webhooks for the workspace.

        Args:
            db: Database session
            workspace_id: workspace UUID
            event_type: Event type (e.g., 'agent.created')
            payload: Event payload

        Returns:
            Dispatch summary dict
        """
        try:
            # Get active webhooks for this workspace and event type
            result = await db.execute(
                select(Webhook).where(
                    Webhook.workspace_id == workspace_id,
                    Webhook.event_type == event_type,
                    Webhook.is_active == True
                )
            )
            webhooks = result.scalars().all()

            if not webhooks:
                logger.debug(
                    f"No webhooks registered for workspace={workspace_id}, "
                    f"event={event_type}"
                )
                return {
                    "dispatched": 0,
                    "succeeded": 0,
                    "failed": 0
                }

            # Dispatch to all webhooks
            results = await asyncio.gather(*[
                self._deliver_webhook(webhook, payload)
                for webhook in webhooks
            ], return_exceptions=True)

            # Count successes and failures
            succeeded = sum(1 for r in results if isinstance(r, dict) and r.get('success'))
            failed = sum(1 for r in results if isinstance(r, Exception) or not r.get('success'))

            logger.info(
                f"Dispatched {len(webhooks)} webhooks for {event_type}: "
                f"{succeeded} succeeded, {failed} failed"
            )

            return {
                "dispatched": len(webhooks),
                "succeeded": succeeded,
                "failed": failed,
                "results": [r if isinstance(r, dict) else {"error": str(r)} for r in results]
            }

        except Exception as e:
            logger.error(f"Failed to dispatch event: {e}")
            return {
                "dispatched": 0,
                "succeeded": 0,
                "failed": 0,
                "error": str(e)
            }

    async def _deliver_webhook(
        self,
        webhook: Webhook,
        payload: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Deliver webhook to a single endpoint with retry logic.

        Args:
            webhook: Webhook model instance
            payload: Event payload

        Returns:
            Delivery result dict
        """
        for attempt in range(self.max_retries):
            try:
                # Generate HMAC signature
                signature = self._generate_signature(
                    payload, webhook.secret
                )

                # Prepare headers
                headers = {
                    "Content-Type": "application/json",
                    "X-Webhook-Signature": signature,
                    "X-Webhook-Event": payload.get("event_type", "unknown"),
                    "X-Webhook-Delivery-ID": str(webhook.id),
                    "X-Webhook-Timestamp": datetime.utcnow().isoformat()
                }

                # Send webhook
                async with httpx.AsyncClient(timeout=self.default_timeout) as client:
                    response = await client.post(
                        webhook.url,
                        json=payload,
                        headers=headers
                    )

                # Check response
                if 200 <= response.status_code < 300:
                    logger.info(
                        f"Webhook delivered successfully: {webhook.url} "
                        f"(attempt {attempt + 1})"
                    )
                    return {
                        "success": True,
                        "status_code": response.status_code,
                        "attempt": attempt + 1,
                        "webhook_id": str(webhook.id)
                    }
                else:
                    logger.warning(
                        f"Webhook failed with status {response.status_code}: "
                        f"{webhook.url} (attempt {attempt + 1})"
                    )

                    # Retry on 5xx errors
                    if response.status_code >= 500 and attempt < self.max_retries - 1:
                        await asyncio.sleep(self.retry_delays[attempt])
                        continue
                    else:
                        return {
                            "success": False,
                            "status_code": response.status_code,
                            "error": "HTTP error",
                            "attempt": attempt + 1,
                            "webhook_id": str(webhook.id)
                        }

            except httpx.TimeoutException:
                logger.warning(
                    f"Webhook timeout: {webhook.url} (attempt {attempt + 1})"
                )
                if attempt < self.max_retries - 1:
                    await asyncio.sleep(self.retry_delays[attempt])
                    continue
                else:
                    return {
                        "success": False,
                        "error": "Timeout after retries",
                        "attempt": attempt + 1,
                        "webhook_id": str(webhook.id)
                    }

            except Exception as e:
                logger.error(
                    f"Webhook delivery error: {webhook.url} - {e} "
                    f"(attempt {attempt + 1})"
                )
                if attempt < self.max_retries - 1:
                    await asyncio.sleep(self.retry_delays[attempt])
                    continue
                else:
                    return {
                        "success": False,
                        "error": str(e),
                        "attempt": attempt + 1,
                        "webhook_id": str(webhook.id)
                    }

        return {
            "success": False,
            "error": "Max retries exceeded",
            "webhook_id": str(webhook.id)
        }

    def _generate_signature(
        self,
        payload: Dict[str, Any],
        secret: str
    ) -> str:
        """
        Generate HMAC SHA-256 signature for payload.

        Args:
            payload: Event payload
            secret: Webhook secret

        Returns:
            HMAC signature (hex)
        """
        payload_str = json.dumps(payload, sort_keys=True)
        signature = hmac.new(
            secret.encode('utf-8'),
            payload_str.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()
        return signature

    @staticmethod
    def verify_signature(
        payload: Dict[str, Any],
        signature: str,
        secret: str
    ) -> bool:
        """
        Verify HMAC signature for incoming webhook.

        Args:
            payload: Event payload
            signature: Provided signature
            secret: Webhook secret

        Returns:
            True if signature is valid
        """
        try:
            payload_str = json.dumps(payload, sort_keys=True)
            expected_signature = hmac.new(
                secret.encode('utf-8'),
                payload_str.encode('utf-8'),
                hashlib.sha256
            ).hexdigest()

            return hmac.compare_digest(signature, expected_signature)

        except Exception as e:
            logger.error(f"Failed to verify signature: {e}")
            return False

    async def trigger_agent_created(
        self,
        db: AsyncSession,
        workspace_id: str,
        agent_data: Dict[str, Any]
    ):
        """
        Trigger 'agent.created' event.

        Args:
            db: Database session
            workspace_id: workspace UUID
            agent_data: Agent data
        """
        payload = {
            "event_type": "agent.created",
            "timestamp": datetime.utcnow().isoformat(),
            "workspace_id": workspace_id,
            "data": agent_data
        }

        await self.dispatch_event(db, workspace_id, "agent.created", payload)

    async def trigger_agent_updated(
        self,
        db: AsyncSession,
        workspace_id: str,
        agent_data: Dict[str, Any]
    ):
        """Trigger 'agent.updated' event."""
        payload = {
            "event_type": "agent.updated",
            "timestamp": datetime.utcnow().isoformat(),
            "workspace_id": workspace_id,
            "data": agent_data
        }

        await self.dispatch_event(db, workspace_id, "agent.updated", payload)

    async def trigger_execution_started(
        self,
        db: AsyncSession,
        workspace_id: str,
        execution_data: Dict[str, Any]
    ):
        """Trigger 'execution.started' event."""
        payload = {
            "event_type": "execution.started",
            "timestamp": datetime.utcnow().isoformat(),
            "workspace_id": workspace_id,
            "data": execution_data
        }

        await self.dispatch_event(db, workspace_id, "execution.started", payload)

    async def trigger_execution_completed(
        self,
        db: AsyncSession,
        workspace_id: str,
        execution_data: Dict[str, Any]
    ):
        """Trigger 'execution.completed' event."""
        payload = {
            "event_type": "execution.completed",
            "timestamp": datetime.utcnow().isoformat(),
            "workspace_id": workspace_id,
            "data": execution_data
        }

        await self.dispatch_event(db, workspace_id, "execution.completed", payload)

    async def trigger_execution_failed(
        self,
        db: AsyncSession,
        workspace_id: str,
        execution_data: Dict[str, Any]
    ):
        """Trigger 'execution.failed' event."""
        payload = {
            "event_type": "execution.failed",
            "timestamp": datetime.utcnow().isoformat(),
            "workspace_id": workspace_id,
            "data": execution_data
        }

        await self.dispatch_event(db, workspace_id, "execution.failed", payload)

    async def trigger_schema_updated(
        self,
        db: AsyncSession,
        workspace_id: str,
        schema_data: Dict[str, Any]
    ):
        """Trigger 'schema.updated' event."""
        payload = {
            "event_type": "schema.updated",
            "timestamp": datetime.utcnow().isoformat(),
            "workspace_id": workspace_id,
            "data": schema_data
        }

        await self.dispatch_event(db, workspace_id, "schema.updated", payload)


# Global instance
webhook_dispatcher_service = WebhookDispatcherService()
