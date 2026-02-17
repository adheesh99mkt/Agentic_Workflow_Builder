-- Migration 010: Add template.clone permission for clone flow (per plan)
-- Idempotent

-- Insert clone_template permission if not exists
INSERT INTO master_permission_menu (id, name, display_name, description, menu_category, url_pattern, http_method, is_menu_item, icon, sort_order, code, resource, action)
SELECT gen_random_uuid(), 'clone_template', 'Clone Template', 'Clone template to create agent', 'agents', '/api/v1/templates/*/clone', 'POST', false, NULL, 17, 'template.clone', 'template', 'clone'
WHERE NOT EXISTS (SELECT 1 FROM master_permission_menu WHERE name = 'clone_template');
