# Database Migrations

This directory contains SQL migration scripts for the B2B AI Agent Platform.

## Running Migrations

### Option 1: Using psql (Recommended)
```bash
psql -U <username> -d <database_name> -f migrations/001_add_mcp_and_b2b_features.sql
```

### Option 2: Using Python
```python
from database import engine
with engine.begin() as conn:
    with open('migrations/001_add_mcp_and_b2b_features.sql') as f:
        conn.execute(text(f.read()))
```

### Option 3: Using Alembic (Future)
```bash
alembic upgrade head
```

## Migration Files

| File | Description | Date |
|------|-------------|------|
| 001_add_mcp_and_b2b_features.sql | Adds MCP integration, webhooks, usage tracking, and feature flags | 2025-01 |

## Migration Details

### 001_add_mcp_and_b2b_features.sql
**Changes:**
- Adds `mcp_config` column to `workspaces` table
- Adds `mcp_memory_id` column to `agents` table
- Adds `usage_count` and `last_used_at` columns to `schema_relationships` table
- Creates `webhooks` table for event-driven integrations
- Creates `usage_metrics` table for billing and quotas
- Creates `feature_flags` table for tiered pricing
- Adds indexes for performance

**Rollback:**
```sql
-- Drop new tables
DROP TABLE IF EXISTS feature_flags;
DROP TABLE IF EXISTS usage_metrics;
DROP TABLE IF EXISTS webhooks;

-- Remove new columns
ALTER TABLE schema_relationships DROP COLUMN IF EXISTS last_used_at;
ALTER TABLE schema_relationships DROP COLUMN IF EXISTS usage_count;
ALTER TABLE agents DROP COLUMN IF EXISTS mcp_memory_id;
ALTER TABLE workspaces DROP COLUMN IF EXISTS mcp_config;
```

## Best Practices

1. **Always backup before migrations** - Create a database backup before running migrations
2. **Test in development first** - Test migrations in a development environment before production
3. **Run during maintenance windows** - For production, run migrations during scheduled maintenance
4. **Monitor after migration** - Check application logs and database performance after migrations
5. **Keep migrations idempotent** - Use `IF NOT EXISTS` and `ADD COLUMN IF NOT EXISTS` clauses

## Verification

After running a migration, verify the changes:

```sql
-- Check new columns exist
\d+ workspaces
\d+ agents
\d+ schema_relationships

-- Check new tables exist
\dt webhooks
\dt usage_metrics
\dt feature_flags

-- Check indexes
\di ix_webhooks_workspace
\di ix_usage_metrics_workspace_period
\di ix_feature_flags_workspace_key
```
