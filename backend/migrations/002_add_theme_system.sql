-- ============================================================
-- THEME SYSTEM MIGRATION
-- Adds master_themes table and user theme selection
-- ============================================================

-- Created: 2026-02-12
-- Purpose: Enable users to select both color themes (dark/light) and UI layout themes

BEGIN;

-- ============================================================
-- 1. CREATE THEME ENUMS
-- ============================================================

-- Color theme options
CREATE TYPE color_theme_enum AS ENUM (
    'light',           -- Default light mode
    'dark',            -- Dark mode
    'auto',            -- System preference
    'high_contrast',   -- High contrast for accessibility
    'blue_light',      -- Reduced blue light (evening mode)
    'nord',            -- Nord color scheme
    'solarized_light', -- Solarized light
    'solarized_dark',  -- Solarized dark
    'dracula',         -- Dracula theme
    'monokai'          -- Monokai theme
);

-- Layout theme options
CREATE TYPE layout_theme_enum AS ENUM (
    'modern',          -- Default modern layout (current design)
    'compact',         -- Compact layout (more density)
    'spacious',        -- Spacious layout (more white space)
    'classic',         -- Classic layout (traditional UI)
    'minimal',         -- Minimal layout (ultra-clean)
    'data_dense'       -- Data-dense layout (for analytics users)
);

COMMENT ON TYPE color_theme_enum IS 'Color theme options for the UI';
COMMENT ON TYPE layout_theme_enum IS 'Layout theme options for the UI structure';

-- ============================================================
-- 2. CREATE MASTER_THEMES TABLE
-- ============================================================

CREATE TABLE master_themes (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    -- Theme identification
    name VARCHAR(100) NOT NULL UNIQUE,           -- e.g., "Dark Modern", "Light Compact"
    display_name VARCHAR(100) NOT NULL,          -- User-friendly name
    description TEXT,                             -- Theme description

    -- Theme configuration
    color_theme color_theme_enum NOT NULL,       -- Color scheme
    layout_theme layout_theme_enum NOT NULL,     -- Layout structure

    -- Theme customization (JSON for flexibility)
    color_config JSONB NOT NULL DEFAULT '{}',    -- Color palette overrides
    layout_config JSONB NOT NULL DEFAULT '{}',   -- Layout settings

    -- Metadata
    is_system_theme BOOLEAN NOT NULL DEFAULT false,  -- True for built-in themes
    is_active BOOLEAN NOT NULL DEFAULT true,         -- Can be selected by users
    preview_image_url TEXT,                          -- Screenshot/preview

    -- For custom themes (future)
    workspace_id UUID REFERENCES workspaces(id) ON DELETE CASCADE,  -- NULL for system themes
    created_by_user_id UUID REFERENCES users(id) ON DELETE SET NULL,

    -- Timestamps
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),

    -- Constraints
    UNIQUE(color_theme, layout_theme, workspace_id)  -- Prevent duplicate combinations per workspace
);

-- Indexes
CREATE INDEX ix_master_themes_active ON master_themes(is_active);
CREATE INDEX ix_master_themes_system ON master_themes(is_system_theme);
CREATE INDEX ix_master_themes_workspace ON master_themes(workspace_id);
CREATE INDEX ix_master_themes_color ON master_themes(color_theme);
CREATE INDEX ix_master_themes_layout ON master_themes(layout_theme);

COMMENT ON TABLE master_themes IS 'Master theme definitions with color and layout variants';
COMMENT ON COLUMN master_themes.color_config IS 'JSON: {primary: "#color", secondary: "#color", accent: "#color", ...}';
COMMENT ON COLUMN master_themes.layout_config IS 'JSON: {sidebarWidth: 280, headerHeight: 64, density: "comfortable", ...}';

-- ============================================================
-- 3. ADD THEME SELECTION TO USERS TABLE
-- ============================================================

ALTER TABLE users ADD COLUMN theme_id UUID REFERENCES master_themes(id) ON DELETE SET NULL;
COMMENT ON COLUMN users.theme_id IS 'User-selected theme (NULL = use default system theme)';

CREATE INDEX ix_users_theme ON users(theme_id);

-- ============================================================
-- 4. SEED SYSTEM THEMES
-- ============================================================

-- System theme color configurations
-- These define the actual color palettes for each theme

-- Helper function to create consistent color configs
CREATE OR REPLACE FUNCTION create_color_config(
    p_primary TEXT,
    p_secondary TEXT,
    p_accent TEXT,
    p_background TEXT,
    p_surface TEXT,
    p_text TEXT,
    p_text_secondary TEXT
) RETURNS JSONB AS $$
BEGIN
    RETURN jsonb_build_object(
        'primary', p_primary,
        'secondary', p_secondary,
        'accent', p_accent,
        'background', p_background,
        'surface', p_surface,
        'text', p_text,
        'textSecondary', p_text_secondary,
        'success', '#10b981',
        'warning', '#f59e0b',
        'error', '#ef4444',
        'info', '#3b82f6'
    );
END;
$$ LANGUAGE plpgsql;

-- Helper function to create layout configs
CREATE OR REPLACE FUNCTION create_layout_config(
    p_sidebar_width INTEGER,
    p_header_height INTEGER,
    p_density TEXT,
    p_border_radius TEXT
) RETURNS JSONB AS $$
BEGIN
    RETURN jsonb_build_object(
        'sidebarWidth', p_sidebar_width,
        'headerHeight', p_header_height,
        'density', p_density,
        'borderRadius', p_border_radius,
        'fontSize', 'medium',
        'spacing', 'medium'
    );
END;
$$ LANGUAGE plpgsql;

-- Insert system themes
-- Light themes
INSERT INTO master_themes (name, display_name, description, color_theme, layout_theme, color_config, layout_config, is_system_theme, is_active)
VALUES
    -- Light Modern (DEFAULT)
    ('light_modern', 'Light Modern', 'Clean and modern light theme - our default look', 'light', 'modern',
     create_color_config('#0ea5e9', '#64748b', '#8b5cf6', '#f8fafc', '#ffffff', '#0f172a', '#64748b'),
     create_layout_config(280, 64, 'comfortable', '0.5rem'),
     true, true),

    -- Light Compact
    ('light_compact', 'Light Compact', 'Information-dense light theme for power users', 'light', 'compact',
     create_color_config('#0ea5e9', '#64748b', '#8b5cf6', '#f8fafc', '#ffffff', '#0f172a', '#64748b'),
     create_layout_config(240, 56, 'compact', '0.375rem'),
     true, true),

    -- Light Spacious
    ('light_spacious', 'Light Spacious', 'Relaxed and spacious light theme', 'light', 'spacious',
     create_color_config('#0ea5e9', '#64748b', '#8b5cf6', '#f8fafc', '#ffffff', '#0f172a', '#64748b'),
     create_layout_config(320, 72, 'spacious', '0.75rem'),
     true, true),

    -- Dark Modern
    ('dark_modern', 'Dark Modern', 'Sleek dark theme for reduced eye strain', 'dark', 'modern',
     create_color_config('#0ea5e9', '#475569', '#8b5cf6', '#0f172a', '#1e293b', '#f1f5f9', '#94a3b8'),
     create_layout_config(280, 64, 'comfortable', '0.5rem'),
     true, true),

    -- Dark Compact
    ('dark_compact', 'Dark Compact', 'Information-dense dark theme', 'dark', 'compact',
     create_color_config('#0ea5e9', '#475569', '#8b5cf6', '#0f172a', '#1e293b', '#f1f5f9', '#94a3b8'),
     create_layout_config(240, 56, 'compact', '0.375rem'),
     true, true),

    -- High Contrast Light
    ('high_contrast_light', 'High Contrast (Light)', 'High contrast light theme for accessibility', 'high_contrast', 'modern',
     create_color_config('#0066cc', '#000000', '#6600cc', '#ffffff', '#f0f0f0', '#000000', '#333333'),
     create_layout_config(280, 64, 'comfortable', '0.25rem'),
     true, true),

    -- High Contrast Dark
    ('high_contrast_dark', 'High Contrast (Dark)', 'High contrast dark theme for accessibility', 'high_contrast', 'modern',
     create_color_config('#00aaff', '#ffffff', '#aa00ff', '#000000', '#1a1a1a', '#ffffff', '#cccccc'),
     create_layout_config(280, 64, 'comfortable', '0.25rem'),
     true, true),

    -- Nord Theme
    ('nord', 'Nord', 'Nordic-inspired color palette', 'nord', 'modern',
     create_color_config('#88c0d0', '#5e81ac', '#b48ead', '#2e3440', '#3b4252', '#eceff4', '#d8dee9'),
     create_layout_config(280, 64, 'comfortable', '0.5rem'),
     true, true),

    -- Dracula Theme
    ('dracula', 'Dracula', 'Popular dark theme with vibrant colors', 'dracula', 'modern',
     create_color_config('#bd93f9', '#6272a4', '#ff79c6', '#282a36', '#44475a', '#f8f8f2', '#6272a4'),
     create_layout_config(280, 64, 'comfortable', '0.5rem'),
     true, true),

    -- Minimal Light
    ('minimal_light', 'Minimal Light', 'Ultra-clean minimal interface', 'light', 'minimal',
     create_color_config('#000000', '#666666', '#0ea5e9', '#ffffff', '#fafafa', '#000000', '#666666'),
     create_layout_config(240, 56, 'spacious', '0rem'),
     true, true),

    -- Data Dense
    ('data_dense_light', 'Data Dense (Light)', 'Maximum information density for analytics', 'light', 'data_dense',
     create_color_config('#0ea5e9', '#64748b', '#8b5cf6', '#ffffff', '#f8fafc', '#0f172a', '#64748b'),
     create_layout_config(220, 48, 'compact', '0.25rem'),
     true, true);

-- Drop helper functions (no longer needed)
DROP FUNCTION create_color_config(TEXT, TEXT, TEXT, TEXT, TEXT, TEXT, TEXT);
DROP FUNCTION create_layout_config(INTEGER, INTEGER, TEXT, TEXT);

-- ============================================================
-- 5. SET DEFAULT THEME FOR EXISTING USERS
-- ============================================================

-- Get the ID of the default theme (light_modern)
DO $$
DECLARE
    default_theme_id UUID;
BEGIN
    SELECT id INTO default_theme_id
    FROM master_themes
    WHERE name = 'light_modern';

    -- Set default theme for existing users (optional - NULL means use system default)
    -- UPDATE users SET theme_id = default_theme_id WHERE theme_id IS NULL;

    RAISE NOTICE 'Default theme ID: %', default_theme_id;
END$$;

-- ============================================================
-- 6. VERIFICATION QUERIES
-- ============================================================

-- Verify themes table created
DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM information_schema.tables WHERE table_name = 'master_themes') THEN
        RAISE EXCEPTION 'master_themes table was not created!';
    END IF;
END$$;

-- Verify users.theme_id column added
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.columns
        WHERE table_name = 'users' AND column_name = 'theme_id'
    ) THEN
        RAISE EXCEPTION 'users.theme_id column was not added!';
    END IF;
END$$;

-- Verify system themes seeded
DO $$
DECLARE
    theme_count INTEGER;
BEGIN
    SELECT COUNT(*) INTO theme_count FROM master_themes WHERE is_system_theme = true;

    IF theme_count < 10 THEN
        RAISE EXCEPTION 'Expected at least 10 system themes, found %', theme_count;
    END IF;

    RAISE NOTICE 'Successfully created % system themes', theme_count;
END$$;

-- Show created themes
SELECT name, display_name, color_theme, layout_theme, is_active
FROM master_themes
WHERE is_system_theme = true
ORDER BY name;

COMMIT;

-- ============================================================
-- ROLLBACK SCRIPT (if needed)
-- ============================================================
-- BEGIN;
-- ALTER TABLE users DROP COLUMN theme_id;
-- DROP TABLE master_themes CASCADE;
-- DROP TYPE color_theme_enum CASCADE;
-- DROP TYPE layout_theme_enum CASCADE;
-- COMMIT;
