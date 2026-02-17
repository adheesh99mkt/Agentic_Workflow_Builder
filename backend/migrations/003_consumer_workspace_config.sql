-- ============================================================
-- CONSUMER WORKSPACE CONFIGURATION
-- Enable consumers to configure database settings and policies for their workspaces
-- ============================================================

-- Created: 2026-02-12
-- Purpose: Allow consumer workspaces to manage workspace database config, naming, and template access

BEGIN;

-- ============================================================
-- 1. ADD CONSUMER CONFIGURATION COLUMNS TO WORKSPACES
-- ============================================================

-- Add workspace configuration fields for consumer workspaces
ALTER TABLE workspaces ADD COLUMN IF NOT EXISTS workspace_config JSONB DEFAULT '{}';

COMMENT ON COLUMN workspaces.workspace_config IS 'Consumer-defined configuration for child workspaces: {
    "db_type_allowed": ["postgresql", "mysql"],
    "db_type_default": "postgresql",
    "naming_pattern": "^[a-z0-9-]{3,50}$",
    "naming_prefix": "ws-",
    "allowed_domains": ["finance", "healthcare"],
    "allowed_templates": ["template-id-1", "template-id-2"]
}';

-- Add flag to indicate if workspace is a consumer (parent) or workspace (child)
-- This is implicit based on parent_workspace_id, but we can add for clarity
ALTER TABLE workspaces ADD COLUMN IF NOT EXISTS is_consumer BOOLEAN DEFAULT false;

COMMENT ON COLUMN workspaces.is_consumer IS 'True if this workspace is a consumer (B2B customer) that can own workspaces';

-- ============================================================
-- 2. UPDATE EXISTING DATA
-- ============================================================

-- Mark all workspaces with no parent as consumers
UPDATE workspaces
SET is_consumer = true
WHERE parent_workspace_id IS NULL;

-- For existing consumer workspaces, set default workspace_config
UPDATE workspaces
SET workspace_config = jsonb_build_object(
    'db_type_allowed', ARRAY['postgresql', 'mysql', 'mssql']::text[],
    'db_type_default', 'postgresql',
    'naming_pattern', '^[a-z0-9-]{3,50}$',
    'naming_prefix', '',
    'naming_suffix', '',
    'allowed_domains', ARRAY['general']::text[],
    'allowed_templates', ARRAY[]::text[],
    'max_workspaces', 100,
    'auto_inherit_db_config', true
)
WHERE is_consumer = true AND (workspace_config IS NULL OR workspace_config = '{}');

-- ============================================================
-- 3. CREATE CONSTRAINT TO ENFORCE DB TYPE INHERITANCE
-- ============================================================

-- Add function to validate workspace db_type against parent's allowed types
CREATE OR REPLACE FUNCTION validate_workspace_db_type()
RETURNS TRIGGER AS $$
DECLARE
    parent_config JSONB;
    parent_db_type TEXT;
    parent_allowed_types TEXT[];
BEGIN
    -- Only validate if this is a workspace (has parent_workspace_id)
    IF NEW.parent_workspace_id IS NOT NULL THEN
        -- Get parent workspace's config
        SELECT workspace_config, db_type::text INTO parent_config, parent_db_type
        FROM workspaces
        WHERE id = NEW.parent_workspace_id;

        -- If parent has workspace_config.auto_inherit_db_config = true
        IF parent_config->>'auto_inherit_db_config' = 'true' THEN
            -- Force workspace to use parent's db_type and db_config
            NEW.db_type = parent_db_type::db_type_enum;

            -- Copy parent's db_config (unless workspace explicitly provides one)
            IF NEW.db_config IS NULL OR NEW.db_config = '{}' THEN
                SELECT db_config INTO NEW.db_config
                FROM workspaces
                WHERE id = NEW.parent_workspace_id;
            END IF;

            RAISE NOTICE 'Workspace % inheriting db_type % and db_config from consumer %',
                         NEW.slug, NEW.db_type, NEW.parent_workspace_id;

        ELSE
            -- If not auto-inherit, validate that workspace db_type is in allowed list
            parent_allowed_types := ARRAY(SELECT jsonb_array_elements_text(parent_config->'db_type_allowed'));

            IF NOT (NEW.db_type::text = ANY(parent_allowed_types)) THEN
                RAISE EXCEPTION 'Workspace db_type % not allowed by consumer. Allowed types: %',
                               NEW.db_type, parent_allowed_types;
            END IF;
        END IF;
    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Create trigger
DROP TRIGGER IF EXISTS enforce_workspace_db_type ON workspaces;
CREATE TRIGGER enforce_workspace_db_type
    BEFORE INSERT OR UPDATE OF db_type, parent_workspace_id
    ON workspaces
    FOR EACH ROW
    EXECUTE FUNCTION validate_workspace_db_type();

-- ============================================================
-- 4. CREATE FUNCTION TO VALIDATE WORKSPACE NAMING
-- ============================================================

CREATE OR REPLACE FUNCTION validate_workspace_naming()
RETURNS TRIGGER AS $$
DECLARE
    parent_config JSONB;
    naming_pattern TEXT;
    naming_prefix TEXT;
    naming_suffix TEXT;
    required_name TEXT;
BEGIN
    -- Only validate if this is a workspace (has parent_workspace_id)
    IF NEW.parent_workspace_id IS NOT NULL THEN
        -- Get parent workspace's workspace config
        SELECT workspace_config INTO parent_config
        FROM workspaces
        WHERE id = NEW.parent_workspace_id;

        -- Extract naming rules
        naming_pattern := parent_config->>'naming_pattern';
        naming_prefix := parent_config->>'naming_prefix';
        naming_suffix := parent_config->>'naming_suffix';

        -- Check prefix
        IF naming_prefix IS NOT NULL AND naming_prefix != '' THEN
            IF NOT (NEW.slug LIKE naming_prefix || '%') THEN
                RAISE EXCEPTION 'Workspace slug must start with prefix: %', naming_prefix;
            END IF;
        END IF;

        -- Check suffix
        IF naming_suffix IS NOT NULL AND naming_suffix != '' THEN
            IF NOT (NEW.slug LIKE '%' || naming_suffix) THEN
                RAISE EXCEPTION 'Workspace slug must end with suffix: %', naming_suffix;
            END IF;
        END IF;

        -- Check pattern
        IF naming_pattern IS NOT NULL AND naming_pattern != '' THEN
            IF NOT (NEW.slug ~ naming_pattern) THEN
                RAISE EXCEPTION 'Workspace slug does not match required pattern: %', naming_pattern;
            END IF;
        END IF;

        RAISE NOTICE 'Workspace slug % validated against consumer naming rules', NEW.slug;
    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Create trigger
DROP TRIGGER IF EXISTS enforce_workspace_naming ON workspaces;
CREATE TRIGGER enforce_workspace_naming
    BEFORE INSERT OR UPDATE OF slug, parent_workspace_id
    ON workspaces
    FOR EACH ROW
    EXECUTE FUNCTION validate_workspace_naming();

-- ============================================================
-- 5. CREATE VIEW FOR CONSUMER WORKSPACE OVERVIEW
-- ============================================================

CREATE OR REPLACE VIEW consumer_workspace_overview AS
SELECT
    c.id AS consumer_id,
    c.name AS consumer_name,
    c.slug AS consumer_slug,
    c.db_type AS consumer_db_type,
    c.workspace_config,
    COUNT(w.id) AS workspace_count,
    c.workspace_config->>'max_workspaces' AS max_workspaces_allowed,
    ARRAY_AGG(w.id) FILTER (WHERE w.id IS NOT NULL) AS workspace_ids,
    ARRAY_AGG(w.name) FILTER (WHERE w.id IS NOT NULL) AS workspace_names,
    ARRAY_AGG(w.slug) FILTER (WHERE w.id IS NOT NULL) AS workspace_slugs,
    c.created_at AS consumer_created_at
FROM workspaces c
LEFT JOIN workspaces w ON w.parent_workspace_id = c.id
WHERE c.is_consumer = true
GROUP BY c.id, c.name, c.slug, c.db_type, c.workspace_config, c.created_at
ORDER BY c.created_at DESC;

COMMENT ON VIEW consumer_workspace_overview IS 'Overview of consumers and their workspaces for platform admin dashboard';

-- ============================================================
-- 6. CREATE INDEXES
-- ============================================================

CREATE INDEX IF NOT EXISTS ix_workspaces_is_consumer ON workspaces(is_consumer);
CREATE INDEX IF NOT EXISTS ix_workspaces_parent_workspace ON workspaces(parent_workspace_id) WHERE parent_workspace_id IS NOT NULL;
CREATE INDEX IF NOT EXISTS ix_workspaces_workspace_config ON workspaces USING GIN(workspace_config);

-- ============================================================
-- 7. VERIFICATION
-- ============================================================

-- Verify workspace_config column exists
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.columns
        WHERE table_name = 'workspaces' AND column_name = 'workspace_config'
    ) THEN
        RAISE EXCEPTION 'workspace_config column was not added!';
    END IF;
END$$;

-- Verify is_consumer column exists
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.columns
        WHERE table_name = 'workspaces' AND column_name = 'is_consumer'
    ) THEN
        RAISE EXCEPTION 'is_consumer column was not added!';
    END IF;
END$$;

-- Verify triggers exist
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.triggers
        WHERE trigger_name = 'enforce_workspace_db_type'
    ) THEN
        RAISE EXCEPTION 'enforce_workspace_db_type trigger was not created!';
    END IF;

    IF NOT EXISTS (
        SELECT 1 FROM information_schema.triggers
        WHERE trigger_name = 'enforce_workspace_naming'
    ) THEN
        RAISE EXCEPTION 'enforce_workspace_naming trigger was not created!';
    END IF;
END$$;

-- Show consumer overview
SELECT * FROM consumer_workspace_overview;

COMMIT;

-- ============================================================
-- USAGE EXAMPLES
-- ============================================================

-- Example 1: Create consumer with workspace config
-- INSERT INTO workspaces (name, slug, status, is_consumer, db_type, db_config, workspace_config)
-- VALUES (
--     'Acme Corp',
--     'acme-corp',
--     'active',
--     true,
--     'postgresql',
--     '{"host": "db.acme.com", "port": 5432, "database": "acme_db"}',
--     '{
--         "db_type_allowed": ["postgresql"],
--         "db_type_default": "postgresql",
--         "naming_pattern": "^acme-[a-z0-9-]{3,40}$",
--         "naming_prefix": "acme-",
--         "allowed_domains": ["finance", "hr", "sales"],
--         "max_workspaces": 50,
--         "auto_inherit_db_config": true
--     }'
-- );

-- Example 2: Create workspace under consumer
-- This will automatically inherit db_type and db_config from parent
-- INSERT INTO workspaces (name, slug, status, parent_workspace_id)
-- VALUES (
--     'Acme Finance Division',
--     'acme-finance',  -- Must match pattern ^acme-[a-z0-9-]{3,40}$
--     'active',
--     (SELECT id FROM workspaces WHERE slug = 'acme-corp')
-- );
-- Result: workspace automatically gets db_type='postgresql' and parent's db_config

-- ============================================================
-- ROLLBACK SCRIPT (if needed)
-- ============================================================
-- BEGIN;
-- DROP VIEW IF EXISTS consumer_workspace_overview;
-- DROP TRIGGER IF EXISTS enforce_workspace_naming ON workspaces;
-- DROP TRIGGER IF EXISTS enforce_workspace_db_type ON workspaces;
-- DROP FUNCTION IF EXISTS validate_workspace_naming();
-- DROP FUNCTION IF EXISTS validate_workspace_db_type();
-- ALTER TABLE workspaces DROP COLUMN IF EXISTS workspace_config;
-- ALTER TABLE workspaces DROP COLUMN IF EXISTS is_consumer;
-- COMMIT;
