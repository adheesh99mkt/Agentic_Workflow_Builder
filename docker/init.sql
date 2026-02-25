-- AI Platform Database Initialization for Docker
-- PostgreSQL 15+ with Row-Level Security (RLS)

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- ============================================================================
-- ENUMS
-- ============================================================================

CREATE TYPE workspace_status_enum AS ENUM ('active', 'suspended', 'inactive');
CREATE TYPE db_type_enum AS ENUM ('postgresql', 'mysql', 'mssql', 'oracle');
CREATE TYPE agent_status_enum AS ENUM ('draft', 'active', 'paused', 'archived');
CREATE TYPE execution_status_enum AS ENUM ('pending', 'running', 'completed', 'failed', 'cancelled');
CREATE TYPE workspace_associate_role_enum AS ENUM ('platform_admin', 'consumer_admin', 'workspace_admin', 'workspace_user', 'workspace_analyst', 'workspace_viewer', 'custom');
CREATE TYPE color_theme_enum AS ENUM ('light', 'dark', 'auto', 'high_contrast', 'blue_light', 'nord', 'solarized_light', 'solarized_dark', 'dracula', 'monokai');
CREATE TYPE layout_theme_enum AS ENUM ('modern', 'compact', 'spacious', 'classic', 'minimal', 'data_dense');

-- ============================================================================
-- TABLES
-- ============================================================================

-- Workspaces Table (Renamed from Workspaces)
CREATE TABLE workspaces (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(255) NOT NULL,
    slug VARCHAR(100) NOT NULL UNIQUE,
    status workspace_status_enum NOT NULL DEFAULT 'active',
    plan_type VARCHAR(50) DEFAULT 'standard',
    parent_workspace_id UUID REFERENCES workspaces(id) ON DELETE SET NULL,
    consumer_id UUID,
    db_type db_type_enum,
    db_config JSONB,
    schema_metadata JSONB,
    schema_version INTEGER DEFAULT 1,
    is_consumer BOOLEAN DEFAULT false,
    workspace_config JSONB DEFAULT '{}',
    settings JSONB DEFAULT '{}',
    mcp_config JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Workspace Associates Table (Renamed from Users)
CREATE TABLE workspace_associates (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    workspace_id UUID REFERENCES workspaces(id) ON DELETE CASCADE,
    keycloak_id UUID NOT NULL UNIQUE,
    email VARCHAR(255) NOT NULL,
    name VARCHAR(255),
    workspace_role_id UUID,
    role_id UUID,
    role workspace_associate_role_enum,
    theme_id UUID,
    created_by_workspace_associate_id UUID REFERENCES workspace_associates(id) ON DELETE SET NULL,
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(workspace_id, email)
);

-- Master Themes Table
CREATE TABLE master_themes (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(100) NOT NULL UNIQUE,
    display_name VARCHAR(100) NOT NULL,
    description TEXT,
    color_theme color_theme_enum NOT NULL,
    layout_theme layout_theme_enum NOT NULL,
    color_config JSONB DEFAULT '{}',
    layout_config JSONB DEFAULT '{}',
    is_system_theme BOOLEAN DEFAULT false,
    is_active BOOLEAN DEFAULT true,
    preview_image_url TEXT,
    workspace_id UUID REFERENCES workspaces(id) ON DELETE CASCADE,
    created_by_workspace_associate_id UUID REFERENCES workspace_associates(id) ON DELETE SET NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Master Roles Table
CREATE TABLE master_roles (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(100) NOT NULL UNIQUE,
    display_name VARCHAR(100) NOT NULL,
    description TEXT,
    keycloak_role_name VARCHAR(100) NOT NULL UNIQUE,
    is_system_role BOOLEAN DEFAULT false,
    hierarchy_level INTEGER NOT NULL,
    workspace_id UUID REFERENCES workspaces(id) ON DELETE CASCADE,
    created_by_workspace_associate_id UUID REFERENCES workspace_associates(id) ON DELETE SET NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Master Permission Menu Table
CREATE TABLE master_permission_menu (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(100) NOT NULL UNIQUE,
    display_name VARCHAR(100) NOT NULL,
    description TEXT,
    menu_category VARCHAR(50),
    url_pattern TEXT NOT NULL,
    http_method VARCHAR(10) DEFAULT 'GET',
    is_menu_item BOOLEAN DEFAULT false,
    icon VARCHAR(50),
    sort_order INTEGER DEFAULT 0,
    parent_menu_id UUID REFERENCES master_permission_menu(id) ON DELETE CASCADE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Workspace Roles Table
CREATE TABLE workspace_roles (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    workspace_id UUID NOT NULL REFERENCES workspaces(id) ON DELETE CASCADE,
    master_role_id UUID REFERENCES master_roles(id) ON DELETE RESTRICT,
    custom_role_name VARCHAR(100),
    custom_role_description TEXT,
    is_system_role BOOLEAN DEFAULT false,
    created_by_workspace_associate_id UUID REFERENCES workspace_associates(id) ON DELETE SET NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Role Permission Menu Mapping Table
CREATE TABLE role_permission_menu_mapping (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    workspace_role_id UUID NOT NULL REFERENCES workspace_roles(id) ON DELETE CASCADE,
    permission_id UUID NOT NULL REFERENCES master_permission_menu(id) ON DELETE CASCADE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Audit Log Table
CREATE TABLE audit_logs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    workspace_id UUID REFERENCES workspaces(id) ON DELETE SET NULL,
    workspace_associate_id UUID REFERENCES workspace_associates(id) ON DELETE SET NULL,
    action VARCHAR(100) NOT NULL,
    resource_type VARCHAR(50) NOT NULL,
    resource_id UUID,
    details JSONB,
    ip_address INET,
    user_agent TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Agents Table
CREATE TABLE agents (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    workspace_id UUID NOT NULL REFERENCES workspaces(id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    agent_type VARCHAR(50) NOT NULL,
    config JSONB DEFAULT '{}',
    status agent_status_enum NOT NULL DEFAULT 'draft',
    created_by_workspace_associate_id UUID REFERENCES workspace_associates(id) ON DELETE SET NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Agent Sessions Table
CREATE TABLE agent_sessions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    agent_id UUID NOT NULL REFERENCES agents(id) ON DELETE CASCADE,
    workspace_id UUID NOT NULL REFERENCES workspaces(id) ON DELETE CASCADE,
    session_data JSONB,
    status execution_status_enum NOT NULL DEFAULT 'pending',
    started_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================================
-- INDEXES
-- ============================================================================

CREATE INDEX idx_workspace_associates_workspace_id ON workspace_associates(workspace_id);
CREATE INDEX idx_workspace_associates_keycloak_id ON workspace_associates(keycloak_id);
CREATE INDEX idx_workspace_associates_workspace_role_id ON workspace_associates(workspace_role_id);
CREATE INDEX idx_workspace_associates_theme_id ON workspace_associates(theme_id);
CREATE INDEX idx_master_themes_workspace_id ON master_themes(workspace_id);
CREATE INDEX idx_master_themes_active ON master_themes(is_active);
CREATE INDEX idx_master_roles_workspace_id ON master_roles(workspace_id);
CREATE INDEX idx_workspace_roles_workspace_id ON workspace_roles(workspace_id);
CREATE INDEX idx_workspace_roles_master_role_id ON workspace_roles(master_role_id);
CREATE INDEX idx_role_permission_menu_mapping_workspace_role_id ON role_permission_menu_mapping(workspace_role_id);
CREATE INDEX idx_role_permission_menu_mapping_permission_id ON role_permission_menu_mapping(permission_id);
CREATE INDEX idx_audit_logs_workspace_id ON audit_logs(workspace_id);
CREATE INDEX idx_audit_logs_created_at ON audit_logs(created_at);
CREATE INDEX idx_agents_workspace_id ON agents(workspace_id);
CREATE INDEX idx_agent_sessions_agent_id ON agent_sessions(agent_id);

-- ============================================================================
-- ROW-LEVEL SECURITY (RLS)
-- ============================================================================

-- Enable RLS on workspace-scoped tables
ALTER TABLE workspace_associates ENABLE ROW LEVEL SECURITY;
ALTER TABLE master_themes ENABLE ROW LEVEL SECURITY;
ALTER TABLE master_roles ENABLE ROW LEVEL SECURITY;
ALTER TABLE workspace_roles ENABLE ROW LEVEL SECURITY;
ALTER TABLE role_permission_menu_mapping ENABLE ROW LEVEL SECURITY;
ALTER TABLE audit_logs ENABLE ROW LEVEL SECURITY;
ALTER TABLE agents ENABLE ROW LEVEL SECURITY;
ALTER TABLE agent_sessions ENABLE ROW LEVEL SECURITY;

-- RLS Policy: Workspace associates can only see data from their workspace
CREATE POLICY workspace_isolation_policy ON workspace_associates
    USING (workspace_id = current_setting('app.current_workspace', true)::uuid);

CREATE POLICY workspace_isolation_policy ON master_themes
    USING (workspace_id = current_setting('app.current_workspace', true)::uuid);

CREATE POLICY workspace_isolation_policy ON master_roles
    USING (workspace_id = current_setting('app.current_workspace', true)::uuid);

CREATE POLICY workspace_isolation_policy ON workspace_roles
    USING (workspace_id = current_setting('app.current_workspace', true)::uuid);

CREATE POLICY workspace_isolation_policy ON role_permission_menu_mapping
    USING (workspace_role_id IN (
        SELECT id FROM workspace_roles
        WHERE workspace_id = current_setting('app.current_workspace', true)::uuid
    ));

CREATE POLICY workspace_isolation_policy ON audit_logs
    USING (workspace_id = current_setting('app.current_workspace', true)::uuid);

CREATE POLICY workspace_isolation_policy ON agents
    USING (workspace_id = current_setting('app.current_workspace', true)::uuid);

CREATE POLICY workspace_isolation_policy ON agent_sessions
    USING (workspace_id = current_setting('app.current_workspace', true)::uuid);

-- ============================================================================
-- FUNCTIONS & TRIGGERS
-- ============================================================================

-- Function to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Apply trigger to tables with updated_at
CREATE TRIGGER update_workspaces_updated_at BEFORE UPDATE ON workspaces
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_workspace_associates_updated_at BEFORE UPDATE ON workspace_associates
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_master_themes_updated_at BEFORE UPDATE ON master_themes
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_master_roles_updated_at BEFORE UPDATE ON master_roles
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_master_permission_menu_updated_at BEFORE UPDATE ON master_permission_menu
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_workspace_roles_updated_at BEFORE UPDATE ON workspace_roles
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_agents_updated_at BEFORE UPDATE ON agents
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_agent_sessions_updated_at BEFORE UPDATE ON agent_sessions
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- ============================================================================
-- SEED DATA (Platform Admin)
-- ============================================================================

-- Insert system roles
INSERT INTO master_roles (name, display_name, description, keycloak_role_name, is_system_role, hierarchy_level)
VALUES
    ('platform_admin', 'Platform Administrator', 'Full platform access - oversees all consumers and workspaces', 'platform_admin', true, 1),
    ('consumer_admin', 'Consumer Administrator', 'Manages consumer workspace and child workspaces', 'consumer_admin', true, 2),
    ('workspace_admin', 'Workspace Administrator', 'Manages individual workspace/workspace', 'workspace_admin', true, 3),
    ('workspace_user', 'Workspace User', 'Basic user access within workspace', 'workspace_user', true, 4);

-- Insert default themes
INSERT INTO master_themes (name, display_name, description, color_theme, layout_theme, is_system_theme, is_active)
VALUES
    ('default_light', 'Default Light', 'Clean light theme with modern layout', 'light', 'modern', true, true),
    ('default_dark', 'Default Dark', 'Dark theme with modern layout', 'dark', 'modern', true, true),
    ('blue_light', 'Blue Light', 'Light theme with blue accents', 'blue_light', 'modern', true, true);

-- Insert demo workspace for testing
INSERT INTO workspaces (name, slug, status, db_type, db_config, schema_metadata)
VALUES (
    'Demo Workspace',
    'demo',
    'active',
    'postgresql',
    '{"host": "localhost", "port": 5432, "database": "demo_db", "username": "demo_user", "password": "encrypted_password"}'::jsonb,
    '{"tables": []}'::jsonb
);

-- Add foreign key constraints after dependent tables are created
ALTER TABLE workspaces ADD CONSTRAINT fk_workspaces_consumer_id FOREIGN KEY (consumer_id) REFERENCES workspace_associates(id) ON DELETE SET NULL;
ALTER TABLE workspace_associates ADD CONSTRAINT fk_workspace_associates_workspace_role_id FOREIGN KEY (workspace_role_id) REFERENCES workspace_roles(id);
ALTER TABLE workspace_associates ADD CONSTRAINT fk_workspace_associates_role_id FOREIGN KEY (role_id) REFERENCES master_roles(id);
ALTER TABLE workspace_associates ADD CONSTRAINT fk_workspace_associates_theme_id FOREIGN KEY (theme_id) REFERENCES master_themes(id) ON DELETE SET NULL;

-- Grant privileges
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO platform_admin;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO platform_admin;

-- Success message
DO $$
BEGIN
    RAISE NOTICE 'AI Platform database initialized successfully!';
    RAISE NOTICE 'Row-Level Security (RLS) enabled on all workspace-scoped tables.';
    RAISE NOTICE 'System roles and default themes created.';
    RAISE NOTICE 'Demo workspace created with slug: demo';
END $$;