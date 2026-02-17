# Fresh DB Bootstrap Plan

**Created:** February 14, 2025  
**Scope:** Drop DB. No migrations. Create schema from models + seed required data.

---

## Overview

1. Drop existing database
2. `create_all` from models (single source of truth)
3. Seed script populates lookup data in correct order
4. Frontend works

---

## Step 1: Schema (from models)

**Source:** `backend/models/__init__.py`

- `init_db()` calls `Base.metadata.create_all` — creates all tables
- No migration files used

---

## Step 2: Seed Data (dependency order)

| # | Table | Data | Notes |
|---|-------|------|-------|
| 1 | `workspaces` | Platform workspace | id = all zeros |
| 2 | `master_roles` | 4 system roles | platform_admin, consumer_admin, workspace_admin, workspace_user |
| 3 | `master_permission_menu` | 24 permissions | URLs, menu items, categories |
| 4 | `workspace_roles` | 4 rows for Platform | One per master_role |
| 5 | `role_permission_menu_mapping` | workspace_role → permission | Per-role permission sets |
| 6 | `master_theme_variants` | Default themes | light, dark, etc. |
| 7 | `master_layout_variants` | Default layouts | modern, compact, etc. |
| 8 | `builders` | 3 builders | report, analyst, domain |

---

## Step 3: Fixed UUIDs

```python
PLATFORM_WORKSPACE_ID = uuid.UUID("00000000-0000-0000-0000-000000000000")

SYSTEM_ROLE_IDS = {
    "platform_admin": uuid.UUID("00000000-0000-0000-0000-000000000001"),
    "consumer_admin": uuid.UUID("00000000-0000-0000-0000-000000000002"),
    "workspace_admin": uuid.UUID("00000000-0000-0000-0000-000000000003"),
    "workspace_user": uuid.UUID("00000000-0000-0000-0000-000000000004"),
}
```

---

## Step 4: Permission Sets per Role

| Role | Permissions |
|------|-------------|
| platform_admin | All 24 |
| consumer_admin | All except view_consumers, manage_consumers, invite_consumer, view_monitoring |
| workspace_admin | view_users, manage_users, manage_user_permissions, invite_workspace_user, view_agents, create_agent, update_agent, delete_agent, execute_agent, view_templates, manage_templates, view_schemas, analyze_schema, view_executions, view_analytics, view_roles, manage_roles |
| workspace_user | view_agents, execute_agent, view_schemas, view_executions |

---

## Step 5: Theme / Layout Seeds

**master_theme_variants** (use `ColorThemeBundleType` enum):
- light, dark, auto, high_contrast, nord, dracula, etc.

**master_layout_variants** (use `LayoutVariants` enum):
- modern, compact, spacious, classic, minimal, data_dense

---

## Step 6: Implementation (Done)

1. `seed_db()` in `backend/seed.py` — dedicated module
2. Idempotent: skips if `master_roles` already has rows
3. Called from `main.py` lifespan after `init_db()`

```python
await init_db()
await seed_db()
```

---

## Files Created/Modified

| File | Change |
|------|--------|
| `backend/seed.py` | **Created** — full seed logic |
| `backend/main.py` | Calls `seed_db()` after `init_db()` in lifespan |

---

## Migrations

**Do not run** any files in `backend/migrations/` — they are for incremental updates only. Fresh DB uses models + seed only.
