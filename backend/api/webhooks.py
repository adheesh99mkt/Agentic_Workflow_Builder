"""
Webhooks API
Manage webhook registrations for event-driven integration.

Endpoints:
- POST /webhooks - Create webhook
- GET /webhooks - List webhooks
- GET /webhooks/{id} - Get webhook
- PUT /webhooks/{id} - Update webhook
- DELETE /webhooks/{id} - Delete webhook
- POST /webhooks/{id}/test - Test webhook delivery
"""

import logging
import uuid
import secrets
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, HttpUrl, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from middleware.auth import get_current_user, TokenData
from models import Webhook, User, Tenant
from services.webhook_dispatcher import webhook_dispatcher

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/webhooks", tags=["webhooks"])


# ==================== Request/Response Models ====================

class WebhookCreate(BaseModel):
    event_type: str = Field(..., description="Event type to subscribe to")
    url: HttpUrl = Field(..., description="Webhook endpoint URL")
    is_active: bool = Field(default=True, description="Whether webhook is active")

    class Config:
        json_schema_extra = {
            "example": {
                "event_type": "agent.created",
                "url": "https://example.com/webhooks/agent-created",
                "is_active": True
            }
        }


class WebhookUpdate(BaseModel):
    url: Optional[HttpUrl] = None
    is_active: Optional[bool] = None


class WebhookResponse(BaseModel):
    id: str
    tenant_id: str
    event_type: str
    url: str
    is_active: bool
    created_at: str

    class Config:
        from_attributes = True


class WebhookWithSecret(WebhookResponse):
    """Response model that includes the secret (only on creation)."""
    secret: str


class WebhookTestRequest(BaseModel):
    test_payload: Optional[dict] = Field(
        default=None,
        description="Optional test payload"
    )


# ==================== API Endpoints ====================

@router.post("/", response_model=WebhookWithSecret, status_code=status.HTTP_201_CREATED)
async def create_webhook(
    webhook_data: WebhookCreate,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """
    Create a new webhook subscription.
    Returns the webhook with secret (only shown once).
    """
    if not current_user.tenant_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Tenant ID required"
        )

    # Validate event type
    valid_events = [
        "agent.created",
        "agent.updated",
        "execution.started",
        "execution.completed",
        "execution.failed",
        "schema.updated"
    ]

    if webhook_data.event_type not in valid_events:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid event type. Must be one of: {', '.join(valid_events)}"
        )

    # Generate secure random secret
    secret = secrets.token_urlsafe(32)

    # Create webhook
    webhook = Webhook(
        id=uuid.uuid4(),
        tenant_id=uuid.UUID(current_user.tenant_id),
        event_type=webhook_data.event_type,
        url=str(webhook_data.url),
        secret=secret,
        is_active=webhook_data.is_active,
        retry_count=3
    )

    db.add(webhook)
    await db.commit()
    await db.refresh(webhook)

    logger.info(
        f"Created webhook {webhook.id} for tenant {current_user.tenant_id}, "
        f"event={webhook_data.event_type}"
    )

    # Return with secret (only shown once)
    return WebhookWithSecret(
        id=str(webhook.id),
        tenant_id=str(webhook.tenant_id),
        event_type=webhook.event_type,
        url=webhook.url,
        is_active=webhook.is_active,
        created_at=webhook.created_at.isoformat(),
        secret=webhook.secret
    )


@router.get("/", response_model=list[WebhookResponse])
async def list_webhooks(
    event_type: Optional[str] = None,
    is_active: Optional[bool] = None,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """
    List all webhooks for the current tenant.
    """
    if not current_user.tenant_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Tenant ID required"
        )

    # Build query
    query = select(Webhook).where(Webhook.tenant_id == uuid.UUID(current_user.tenant_id))

    if event_type:
        query = query.where(Webhook.event_type == event_type)

    if is_active is not None:
        query = query.where(Webhook.is_active == is_active)

    result = await db.execute(query)
    webhooks = result.scalars().all()

    return [
        WebhookResponse(
            id=str(webhook.id),
            tenant_id=str(webhook.tenant_id),
            event_type=webhook.event_type,
            url=webhook.url,
            is_active=webhook.is_active,
            created_at=webhook.created_at.isoformat()
        )
        for webhook in webhooks
    ]


@router.get("/{webhook_id}", response_model=WebhookResponse)
async def get_webhook(
    webhook_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """
    Get a specific webhook by ID.
    """
    if not current_user.tenant_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Tenant ID required"
        )

    result = await db.execute(
        select(Webhook).where(
            Webhook.id == uuid.UUID(webhook_id),
            Webhook.tenant_id == uuid.UUID(current_user.tenant_id)
        )
    )
    webhook = result.scalar_one_or_none()

    if not webhook:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Webhook not found"
        )

    return WebhookResponse(
        id=str(webhook.id),
        tenant_id=str(webhook.tenant_id),
        event_type=webhook.event_type,
        url=webhook.url,
        is_active=webhook.is_active,
        created_at=webhook.created_at.isoformat()
    )


@router.put("/{webhook_id}", response_model=WebhookResponse)
async def update_webhook(
    webhook_id: str,
    webhook_update: WebhookUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """
    Update a webhook.
    """
    if not current_user.tenant_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Tenant ID required"
        )

    result = await db.execute(
        select(Webhook).where(
            Webhook.id == uuid.UUID(webhook_id),
            Webhook.tenant_id == uuid.UUID(current_user.tenant_id)
        )
    )
    webhook = result.scalar_one_or_none()

    if not webhook:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Webhook not found"
        )

    # Update fields
    if webhook_update.url is not None:
        webhook.url = str(webhook_update.url)

    if webhook_update.is_active is not None:
        webhook.is_active = webhook_update.is_active

    await db.commit()
    await db.refresh(webhook)

    logger.info(f"Updated webhook {webhook_id}")

    return WebhookResponse(
        id=str(webhook.id),
        tenant_id=str(webhook.tenant_id),
        event_type=webhook.event_type,
        url=webhook.url,
        is_active=webhook.is_active,
        created_at=webhook.created_at.isoformat()
    )


@router.delete("/{webhook_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_webhook(
    webhook_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """
    Delete a webhook.
    """
    if not current_user.tenant_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Tenant ID required"
        )

    result = await db.execute(
        select(Webhook).where(
            Webhook.id == uuid.UUID(webhook_id),
            Webhook.tenant_id == uuid.UUID(current_user.tenant_id)
        )
    )
    webhook = result.scalar_one_or_none()

    if not webhook:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Webhook not found"
        )

    await db.delete(webhook)
    await db.commit()

    logger.info(f"Deleted webhook {webhook_id}")

    return None


@router.post("/{webhook_id}/test")
async def test_webhook(
    webhook_id: str,
    test_request: WebhookTestRequest,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """
    Test webhook delivery with a sample payload.
    """
    if not current_user.tenant_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Tenant ID required"
        )

    result = await db.execute(
        select(Webhook).where(
            Webhook.id == uuid.UUID(webhook_id),
            Webhook.tenant_id == uuid.UUID(current_user.tenant_id)
        )
    )
    webhook = result.scalar_one_or_none()

    if not webhook:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Webhook not found"
        )

    # Create test payload
    test_payload = test_request.test_payload or {
        "event_type": webhook.event_type,
        "timestamp": "2026-02-10T10:00:00Z",
        "tenant_id": current_user.tenant_id,
        "data": {
            "test": True,
            "message": "This is a test webhook delivery"
        }
    }

    # Deliver webhook
    delivery_result = await webhook_dispatcher._deliver_webhook(webhook, test_payload)

    return {
        "webhook_id": webhook_id,
        "test_sent": True,
        "delivery_result": delivery_result
    }
