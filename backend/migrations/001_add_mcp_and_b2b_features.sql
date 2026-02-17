-- Migration: Add MCP Integration and B2B Features
-- Description: Adds support for MCP layer, webhooks, usage tracking, and feature flags
-- Version: 001
-- Date: 2025-01-XX

-- ============================================================
-- 1. ADD COLUMNS TO EXISTING TABLES
-- ============================================================

-- Add MCP configuration to workspaces
ALTER TABLE workspaces
ADD COLUMN IF NOT EXISTS mcp_config JSONB DEFAULT '{}';

-- Add MCP memory identifier to agents
ALTER TABLE agents
ADD COLUMN IF NOT EXISTS mcp_memory_id TEXT;

-- Add relationship reinforcement learning columns
ALTER TABLE schema_relationships
ADD COLUMN IF NOT EXISTS usage_count INTEGER DEFAULT 0,
ADD COLUMN IF NOT EXISTS last_used_at TIMESTAMP WITH TIME ZONE;

-- ============================================================
-- 2. CREATE NEW TABLES
-- ============================================================

-- Webhooks for event-driven integrations
CREATE TABLE IF NOT EXISTS webhooks (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    workspace_id UUID NOT NULL REFERENCES workspaces(id) ON DELETE CASCADE,
    event_type VARCHAR(50) NOT NULL,
    url TEXT NOT NULL,
    secret TEXT NOT NULL,
    is_active BOOLEAN DEFAULT true,
    retry_count INTEGER DEFAULT 3,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Usage metrics for billing and quotas
CREATE TABLE IF NOT EXISTS usage_metrics (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    workspace_id UUID NOT NULL REFERENCES workspaces(id) ON DELETE CASCADE,
    metric_type VARCHAR(50) NOT NULL,
    value DECIMAL NOT NULL,
    period_start TIMESTAMP WITH TIME ZONE NOT NULL,
    period_end TIMESTAMP WITH TIME ZONE NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Feature flags for tiered pricing
CREATE TABLE IF NOT EXISTS feature_flags (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    workspace_id UUID NOT NULL REFERENCES workspaces(id) ON DELETE CASCADE,
    feature_key VARCHAR(100) NOT NULL,
    is_enabled BOOLEAN DEFAULT false,
    config JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(workspace_id, feature_key)
);

-- ============================================================
-- 3. CREATE INDEXES
-- ============================================================

CREATE INDEX IF NOT EXISTS ix_webhooks_workspace ON webhooks(workspace_id);
CREATE INDEX IF NOT EXISTS ix_usage_metrics_workspace_period ON usage_metrics(workspace_id, period_start);
CREATE INDEX IF NOT EXISTS ix_feature_flags_workspace_key ON feature_flags(workspace_id, feature_key);

-- ============================================================
-- 4. COMMENTS FOR DOCUMENTATION
-- ============================================================

COMMENT ON COLUMN workspaces.mcp_config IS 'MCP integration configuration including storage path, embedding model, and vector dimensions';
COMMENT ON COLUMN agents.mcp_memory_id IS 'Identifier for MCP memory storage to enable cross-session learning';
COMMENT ON COLUMN schema_relationships.usage_count IS 'Number of times this relationship was used in queries (for reinforcement learning)';
COMMENT ON COLUMN schema_relationships.last_used_at IS 'Last time this relationship was used (for relevance scoring)';

COMMENT ON TABLE webhooks IS 'Event-driven webhooks for agent.created, execution.completed, schema.updated events';
COMMENT ON TABLE usage_metrics IS 'Usage tracking for billing: executions, llm_tokens, storage_gb, api_calls';
COMMENT ON TABLE feature_flags IS 'Per-workspace feature toggles: mcp_integration, advanced_analytics, domain_templates, api_access, webhooks';

-- ============================================================
-- 5. SEED DEFAULT FEATURE FLAGS (OPTIONAL)
-- ============================================================

-- You can uncomment this to seed default feature flags for existing workspaces
-- INSERT INTO feature_flags (workspace_id, feature_key, is_enabled, config)
-- SELECT id, 'mcp_integration', false, '{}'::jsonb FROM workspaces
-- ON CONFLICT (workspace_id, feature_key) DO NOTHING;

-- INSERT INTO feature_flags (workspace_id, feature_key, is_enabled, config)
-- SELECT id, 'webhooks', false, '{}'::jsonb FROM workspaces
-- ON CONFLICT (workspace_id, feature_key) DO NOTHING;

-- INSERT INTO feature_flags (workspace_id, feature_key, is_enabled, config)
-- SELECT id, 'advanced_analytics', true, '{}'::jsonb FROM workspaces
-- ON CONFLICT (workspace_id, feature_key) DO NOTHING;

-- ============================================================
-- 6. VERIFICATION QUERIES
-- ============================================================

-- Verify new columns
SELECT
    'workspaces' as table_name,
    column_name,
    data_type
FROM information_schema.columns
WHERE table_name = 'workspaces' AND column_name = 'mcp_config';

SELECT
    'agents' as table_name,
    column_name,
    data_type
FROM information_schema.columns
WHERE table_name = 'agents' AND column_name = 'mcp_memory_id';

SELECT
    'schema_relationships' as table_name,
    column_name,
    data_type
FROM information_schema.columns
WHERE table_name = 'schema_relationships'
AND column_name IN ('usage_count', 'last_used_at');

-- Verify new tables
SELECT table_name
FROM information_schema.tables
WHERE table_name IN ('webhooks', 'usage_metrics', 'feature_flags');

-- Verify indexes
SELECT indexname
FROM pg_indexes
WHERE tablename IN ('webhooks', 'usage_metrics', 'feature_flags');
