-- Migration: Add agent_sessions and workspace_schema_versions tables
-- Purpose: Support conversational agent refinement and schema versioning

-- 1. Agent Sessions Table
-- Stores conversational context for agent customization
CREATE TABLE IF NOT EXISTS agent_sessions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    workspace_id UUID NOT NULL REFERENCES workspaces(id) ON DELETE CASCADE,
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    agent_id UUID REFERENCES agents(id) ON DELETE CASCADE,
    
    -- Session state
    status VARCHAR(50) NOT NULL DEFAULT 'active', -- active, completed, abandoned
    session_type VARCHAR(50) NOT NULL, -- creation, refinement, execution
    
    -- Conversational context
    context JSONB NOT NULL DEFAULT '{}',
    -- Structure: {
    --   "messages": [{"role": "user|assistant", "content": "..."}],
    --   "current_workflow": {...},
    --   "clarifications": [...],
    --   "iterations": 0
    -- }
    
    -- Metadata
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    completed_at TIMESTAMP WITH TIME ZONE,
    
    -- Indexes
    CONSTRAINT agent_sessions_workspace_id_fkey FOREIGN KEY (workspace_id) REFERENCES workspaces(id),
    CONSTRAINT agent_sessions_user_id_fkey FOREIGN KEY (user_id) REFERENCES users(id)
);

-- Indexes for agent_sessions
CREATE INDEX idx_agent_sessions_workspace_id ON agent_sessions(workspace_id);
CREATE INDEX idx_agent_sessions_user_id ON agent_sessions(user_id);
CREATE INDEX idx_agent_sessions_agent_id ON agent_sessions(agent_id);
CREATE INDEX idx_agent_sessions_status ON agent_sessions(status);
CREATE INDEX idx_agent_sessions_created_at ON agent_sessions(created_at DESC);

-- RLS for agent_sessions
ALTER TABLE agent_sessions ENABLE ROW LEVEL SECURITY;

CREATE POLICY agent_sessions_workspace_isolation ON agent_sessions
    USING (workspace_id = current_setting('app.current_workspace')::uuid);


-- 2. Workspace Schema Versions Table
-- Tracks schema changes over time for auditing and rollback
CREATE TABLE IF NOT EXISTS workspace_schema_versions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    workspace_id UUID NOT NULL REFERENCES workspaces(id) ON DELETE CASCADE,
    
    -- Version info
    version INTEGER NOT NULL,
    schema_metadata JSONB NOT NULL,
    -- Structure: {
    --   "tables": [
    --     {
    --       "name": "orders",
    --       "description": "...",
    --       "columns": [...],
    --       "relations": [...]
    --     }
    --   ]
    -- }
    
    -- Upload info
    uploaded_by UUID NOT NULL REFERENCES users(id),
    upload_source VARCHAR(255), -- csv, api, manual
    
    -- Validation
    validation_status VARCHAR(50) NOT NULL DEFAULT 'pending', -- pending, valid, invalid
    validation_errors JSONB,
    
    -- Metadata
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    
    -- Constraints
    CONSTRAINT workspace_schema_versions_workspace_id_fkey FOREIGN KEY (workspace_id) REFERENCES workspaces(id),
    CONSTRAINT workspace_schema_versions_uploaded_by_fkey FOREIGN KEY (uploaded_by) REFERENCES users(id),
    CONSTRAINT workspace_schema_versions_unique_version UNIQUE (workspace_id, version)
);

-- Indexes for workspace_schema_versions
CREATE INDEX idx_workspace_schema_versions_workspace_id ON workspace_schema_versions(workspace_id);
CREATE INDEX idx_workspace_schema_versions_version ON workspace_schema_versions(workspace_id, version DESC);
CREATE INDEX idx_workspace_schema_versions_active ON workspace_schema_versions(workspace_id, is_active) WHERE is_active = TRUE;
CREATE INDEX idx_workspace_schema_versions_created_at ON workspace_schema_versions(created_at DESC);

-- RLS for workspace_schema_versions
ALTER TABLE workspace_schema_versions ENABLE ROW LEVEL SECURITY;

CREATE POLICY workspace_schema_versions_workspace_isolation ON workspace_schema_versions
    USING (workspace_id = current_setting('app.current_workspace')::uuid);


-- 3. Update trigger for agent_sessions.updated_at
CREATE OR REPLACE FUNCTION update_agent_sessions_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER agent_sessions_updated_at_trigger
    BEFORE UPDATE ON agent_sessions
    FOR EACH ROW
    EXECUTE FUNCTION update_agent_sessions_updated_at();


-- 4. Function to get latest schema version for a workspace
CREATE OR REPLACE FUNCTION get_latest_schema_version(p_workspace_id UUID)
RETURNS workspace_schema_versions AS $$
DECLARE
    v_schema workspace_schema_versions;
BEGIN
    SELECT * INTO v_schema
    FROM workspace_schema_versions
    WHERE workspace_id = p_workspace_id
      AND is_active = TRUE
    ORDER BY version DESC
    LIMIT 1;
    
    RETURN v_schema;
END;
$$ LANGUAGE plpgsql;


-- 5. Function to increment schema version
CREATE OR REPLACE FUNCTION get_next_schema_version(p_workspace_id UUID)
RETURNS INTEGER AS $$
DECLARE
    v_max_version INTEGER;
BEGIN
    SELECT COALESCE(MAX(version), 0) INTO v_max_version
    FROM workspace_schema_versions
    WHERE workspace_id = p_workspace_id;
    
    RETURN v_max_version + 1;
END;
$$ LANGUAGE plpgsql;


-- 6. Add comments for documentation
COMMENT ON TABLE agent_sessions IS 'Stores conversational context for agent creation and refinement';
COMMENT ON COLUMN agent_sessions.context IS 'JSONB containing conversation history, workflow state, and clarifications';
COMMENT ON COLUMN agent_sessions.session_type IS 'Type of session: creation (new agent), refinement (editing), execution (running)';

COMMENT ON TABLE workspace_schema_versions IS 'Tracks schema uploads and changes over time for each workspace';
COMMENT ON COLUMN workspace_schema_versions.schema_metadata IS 'Normalized JSON structure of database schema';
COMMENT ON COLUMN workspace_schema_versions.version IS 'Incrementing version number for this workspace';
COMMENT ON COLUMN workspace_schema_versions.is_active IS 'Only one version should be active at a time';


-- 7. Grant permissions (adjust based on your user roles)
GRANT SELECT, INSERT, UPDATE, DELETE ON agent_sessions TO platform_admin;
GRANT SELECT, INSERT, UPDATE ON agent_sessions TO workspace_admin;
GRANT SELECT, INSERT, UPDATE ON agent_sessions TO workspace_user;

GRANT SELECT, INSERT, UPDATE ON workspace_schema_versions TO platform_admin;
GRANT SELECT, INSERT, UPDATE ON workspace_schema_versions TO workspace_admin;
GRANT SELECT ON workspace_schema_versions TO workspace_user;
