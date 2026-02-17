-- ============================================================
-- DATABASE CLEANUP MIGRATION
-- Removes unused tables and fixes inconsistent schema
-- ============================================================

-- Created: 2026-02-12
-- Author: Database cleanup analysis

BEGIN;

-- ============================================================
-- 1. DROP UNUSED TABLES
-- ============================================================

-- Drop workspace_memberships table (unused - users have direct workspace_id)
-- NOTE: This table is not referenced anywhere in the codebase
DROP TABLE IF EXISTS workspace_memberships CASCADE;
COMMENT ON SCHEMA public IS 'Removed workspace_memberships: unused multi-workspace membership tracking';

-- Drop external_integrations table (unused - webhooks handle this)
-- NOTE: Only defined in models, never used in APIs or services
DROP TABLE IF EXISTS external_integrations CASCADE;
COMMENT ON SCHEMA public IS 'Removed external_integrations: redundant with webhooks table';

-- ============================================================
-- 2. FIX ENUM USAGE IN AGENT_SESSIONS
-- ============================================================

-- Currently agent_sessions uses String(50) for status and session_type
-- But SessionStatus and SessionType enums exist
-- Option 1: Enforce enum types (recommended)
-- Option 2: Remove unused enums from code

-- Check if enum types exist
DO $$
BEGIN
    -- Create session_status_enum if it doesn't exist
    IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'session_status_enum') THEN
        CREATE TYPE session_status_enum AS ENUM ('active', 'completed', 'abandoned');
    END IF;

    -- Create session_type_enum if it doesn't exist
    IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'session_type_enum') THEN
        CREATE TYPE session_type_enum AS ENUM ('creation', 'refinement', 'execution');
    END IF;
END$$;

-- Migrate agent_sessions.status to use enum
-- First ensure all existing values are valid
UPDATE agent_sessions
SET status = LOWER(status)
WHERE status IS NOT NULL;

-- Convert to lowercase 'active' if invalid
UPDATE agent_sessions
SET status = 'active'
WHERE status NOT IN ('active', 'completed', 'abandoned');

-- Alter column to use enum
ALTER TABLE agent_sessions
    ALTER COLUMN status TYPE session_status_enum USING status::session_status_enum;

-- Migrate agent_sessions.session_type to use enum
-- First ensure all existing values are valid
UPDATE agent_sessions
SET session_type = LOWER(session_type)
WHERE session_type IS NOT NULL;

-- Convert to 'creation' if invalid
UPDATE agent_sessions
SET session_type = 'creation'
WHERE session_type NOT IN ('creation', 'refinement', 'execution');

-- Alter column to use enum
ALTER TABLE agent_sessions
    ALTER COLUMN session_type TYPE session_type_enum USING session_type::session_type_enum;

-- ============================================================
-- 3. VERIFICATION QUERIES
-- ============================================================

-- Verify workspace_memberships is dropped
DO $$
BEGIN
    IF EXISTS (SELECT 1 FROM information_schema.tables WHERE table_name = 'workspace_memberships') THEN
        RAISE EXCEPTION 'workspace_memberships table still exists!';
    END IF;
END$$;

-- Verify external_integrations is dropped
DO $$
BEGIN
    IF EXISTS (SELECT 1 FROM information_schema.tables WHERE table_name = 'external_integrations') THEN
        RAISE EXCEPTION 'external_integrations table still exists!';
    END IF;
END$$;

-- Verify agent_sessions columns are using enums
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1
        FROM information_schema.columns
        WHERE table_name = 'agent_sessions'
        AND column_name = 'status'
        AND udt_name = 'session_status_enum'
    ) THEN
        RAISE EXCEPTION 'agent_sessions.status is not using session_status_enum!';
    END IF;

    IF NOT EXISTS (
        SELECT 1
        FROM information_schema.columns
        WHERE table_name = 'agent_sessions'
        AND column_name = 'session_type'
        AND udt_name = 'session_type_enum'
    ) THEN
        RAISE EXCEPTION 'agent_sessions.session_type is not using session_type_enum!';
    END IF;
END$$;

COMMIT;

-- ============================================================
-- ROLLBACK SCRIPT (if needed)
-- ============================================================
-- BEGIN;
--
-- -- Recreate workspace_memberships
-- CREATE TABLE workspace_memberships (
--     id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
--     user_id UUID REFERENCES users(id) ON DELETE CASCADE NOT NULL,
--     workspace_id UUID REFERENCES workspaces(id) ON DELETE CASCADE NOT NULL,
--     workspace_role_id UUID REFERENCES workspace_roles(id) ON DELETE SET NULL,
--     is_active BOOLEAN DEFAULT true,
--     created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
--     UNIQUE(user_id, workspace_id)
-- );
-- CREATE INDEX ix_workspace_memberships_user_workspace ON workspace_memberships(user_id, workspace_id);
--
-- -- Recreate external_integrations
-- CREATE TABLE external_integrations (
--     id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
--     workspace_id UUID REFERENCES workspaces(id) ON DELETE CASCADE NOT NULL,
--     provider VARCHAR(100) NOT NULL,
--     config_json JSONB NOT NULL,
--     status VARCHAR(50) DEFAULT 'active',
--     created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
--     updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
-- );
--
-- -- Revert agent_sessions columns to string
-- ALTER TABLE agent_sessions
--     ALTER COLUMN status TYPE VARCHAR(50);
-- ALTER TABLE agent_sessions
--     ALTER COLUMN session_type TYPE VARCHAR(50);
--
-- DROP TYPE IF EXISTS session_status_enum CASCADE;
-- DROP TYPE IF EXISTS session_type_enum CASCADE;
--
-- COMMIT;
