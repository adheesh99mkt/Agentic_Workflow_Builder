"""
Theme API endpoints
Workspace theme and layout management — stored in workspace_config JSONB.

Theme data shape (inside workspace_config):
  { "theme": { "primary_hsl": "222 47% 20%", "template": "classic" } }
"""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from pydantic import BaseModel
from typing import Optional, List
import uuid

from backend.database import get_db
from backend.models import Workspace
from backend.middleware.auth import get_current_user, require_any_role, TokenData

theme_router = APIRouter(prefix="/theme", tags=["theme"])


# ── Pydantic schemas ──────────────────────────────────────────────────────────

class ThemeConfig(BaseModel):
    primary_hsl: str   # e.g. "222 47% 20%"
    template: str      # "classic" | "minimal" | "enterprise" | "modern" | "compact"


class ApplyThemeRequest(BaseModel):
    config: ThemeConfig
    # IDs of consumer workspaces to cascade to (platform_admin only)
    target_workspace_ids: Optional[List[str]] = None


class WorkspaceThemeItem(BaseModel):
    id: str
    name: str
    is_consumer: bool
    status: str
    child_count: Optional[int] = None
    theme_config: Optional[dict] = None


# ── Helpers ───────────────────────────────────────────────────────────────────

async def _apply_to_workspace(
    db: AsyncSession, ws_id: uuid.UUID, theme_dict: dict
) -> bool:
    """Apply theme dict to a single workspace. Returns True if workspace found."""
    result = await db.execute(select(Workspace).where(Workspace.id == ws_id))
    ws = result.scalar_one_or_none()
    if not ws:
        return False
    # Reassign whole dict so SQLAlchemy tracks the JSONB change
    new_config = dict(ws.workspace_config or {})
    new_config["theme"] = theme_dict
    ws.workspace_config = new_config
    return True


# ── Endpoints ─────────────────────────────────────────────────────────────────

@theme_router.get("/current", response_model=dict)
async def get_current_theme(
    current_user: TokenData = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Return the active theme config for the current workspace."""
    defaults = {"primary_hsl": "222 47% 20%", "template": "classic"}

    if not current_user.workspace_id:
        return defaults

    result = await db.execute(
        select(Workspace).where(Workspace.id == uuid.UUID(current_user.workspace_id))
    )
    ws = result.scalar_one_or_none()
    if not ws:
        return defaults

    theme = (ws.workspace_config or {}).get("theme", {})
    return {
        "primary_hsl": theme.get("primary_hsl", defaults["primary_hsl"]),
        "template": theme.get("template", defaults["template"]),
    }


@theme_router.get("/workspaces", response_model=List[WorkspaceThemeItem])
async def list_theme_target_workspaces(
    current_user: TokenData = Depends(
        require_any_role(["platform_admin", "consumer_admin", "workspace_admin"])
    ),
    db: AsyncSession = Depends(get_db),
):
    """
    List workspaces available for theme distribution.
      platform_admin  → all consumer workspaces (is_consumer = True)
      consumer_admin  → all child workspaces (parent_workspace_id = current workspace)
    """
    is_platform_admin = "platform_admin" in current_user.roles

    if is_platform_admin:
        result = await db.execute(
            select(Workspace).where(Workspace.is_consumer == True)  # noqa: E712
        )
        workspaces = result.scalars().all()

        items: List[WorkspaceThemeItem] = []
        for ws in workspaces:
            child_count_result = await db.execute(
                select(func.count(Workspace.id)).where(
                    Workspace.parent_workspace_id == ws.id
                )
            )
            child_count = child_count_result.scalar() or 0
            items.append(
                WorkspaceThemeItem(
                    id=str(ws.id),
                    name=ws.name,
                    is_consumer=ws.is_consumer,
                    status=ws.status.value,
                    child_count=child_count,
                    theme_config=(ws.workspace_config or {}).get("theme"),
                )
            )
        return items

    # Consumer admin / workspace_admin
    if not current_user.workspace_id:
        return []

    result = await db.execute(
        select(Workspace).where(
            Workspace.parent_workspace_id == uuid.UUID(current_user.workspace_id)
        )
    )
    workspaces = result.scalars().all()
    return [
        WorkspaceThemeItem(
            id=str(ws.id),
            name=ws.name,
            is_consumer=ws.is_consumer,
            status=ws.status.value,
            child_count=None,
            theme_config=(ws.workspace_config or {}).get("theme"),
        )
        for ws in workspaces
    ]


@theme_router.get("/public-vars", response_model=dict)
async def get_public_theme_vars(
    db: AsyncSession = Depends(get_db),
):
    """
    Public endpoint — NO authentication required.
    Returns the platform-level workspace's saved theme as CSS variable values.
    Called by the Keycloak login/register pages to apply the live brand theme.
    """
    defaults = {"primary_hsl": "221 83% 53%", "template": "classic"}

    # Platform workspace: no parent, not a consumer workspace
    result = await db.execute(
        select(Workspace)
        .where(Workspace.parent_workspace_id.is_(None))
        .where(Workspace.is_consumer == False)  # noqa: E712
        .limit(1)
    )
    ws = result.scalar_one_or_none()
    if not ws:
        return defaults

    theme = (ws.workspace_config or {}).get("theme", {})
    return {
        "primary_hsl": theme.get("primary_hsl", defaults["primary_hsl"]),
        "template": theme.get("template", defaults["template"]),
    }


@theme_router.post("/apply", response_model=dict)
async def apply_theme(
    body: ApplyThemeRequest,
    current_user: TokenData = Depends(
        require_any_role(["platform_admin", "consumer_admin", "workspace_admin"])
    ),
    db: AsyncSession = Depends(get_db),
):
    """
    Apply theme to workspace(s).

    Platform admin:
      - target_workspace_ids omitted / empty → no workspace updated (own scope only)
      - target_workspace_ids = [id1, id2]   → cascade to those consumer workspaces
                                               AND all their children

    Consumer admin / workspace_admin:
      - Automatically cascades to own workspace + all child workspaces
      - target_workspace_ids is ignored
    """
    is_platform_admin = "platform_admin" in current_user.roles
    theme_dict = body.config.model_dump()
    updated_ids: List[str] = []

    async def cascade(ws_id: uuid.UUID) -> None:
        ok = await _apply_to_workspace(db, ws_id, theme_dict)
        if ok:
            updated_ids.append(str(ws_id))
        child_result = await db.execute(
            select(Workspace).where(Workspace.parent_workspace_id == ws_id)
        )
        for child in child_result.scalars().all():
            await cascade(child.id)

    if is_platform_admin:
        for ws_id_str in (body.target_workspace_ids or []):
            try:
                await cascade(uuid.UUID(ws_id_str))
            except ValueError:
                pass
    else:
        if current_user.workspace_id:
            await cascade(uuid.UUID(current_user.workspace_id))

    await db.commit()
    return {"updated": updated_ids, "count": len(updated_ids)}


