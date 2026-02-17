-- Migration 009: Extend MasterPermissionMenu with code, resource, action
-- Aligns with RBAC transformation plan: <resource>.<action> permission identity
-- Run after init_db / create_all

-- 1. Add new columns (nullable for backfill)
ALTER TABLE master_permission_menu ADD COLUMN IF NOT EXISTS code VARCHAR(150);
ALTER TABLE master_permission_menu ADD COLUMN IF NOT EXISTS resource VARCHAR(50);
ALTER TABLE master_permission_menu ADD COLUMN IF NOT EXISTS action VARCHAR(50);

-- 2. Drop unique constraint on sort_order (breaks nested trees)
ALTER TABLE master_permission_menu DROP CONSTRAINT IF EXISTS master_permission_menu_sort_order_key;
ALTER TABLE master_permission_menu DROP CONSTRAINT IF EXISTS ix_master_permission_menu_sort_order;

-- 3. Backfill will be handled by application seeding (see scripts/seed.py)

-- 4. Unique index on code (nullable OK for backward compat)
CREATE UNIQUE INDEX IF NOT EXISTS ix_master_permission_menu_code ON master_permission_menu(code) WHERE code IS NOT NULL;
