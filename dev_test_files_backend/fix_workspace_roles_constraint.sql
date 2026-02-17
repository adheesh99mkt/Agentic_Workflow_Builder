-- Fix workspace_roles UNIQUE constraint
-- Problem: UNIQUE(workspace_id, master_role_id) prevents multiple custom roles based on same master_role
-- Solution: Replace with partial UNIQUE index that only applies to system roles

-- Step 1: Drop the global UNIQUE constraint
ALTER TABLE workspace_roles
DROP CONSTRAINT IF EXISTS workspace_roles_workspace_id_master_role_id_key;

-- Step 2: Create partial UNIQUE index (only for system roles)
-- This ensures each workspace has exactly 1 system role per master_role
-- But allows unlimited custom roles based on same master_role
CREATE UNIQUE INDEX IF NOT EXISTS idx_workspace_roles_system_unique
ON workspace_roles(workspace_id, master_role_id)
WHERE is_system_role = TRUE;

-- Verify the fix
SELECT
    indexname,
    indexdef
FROM pg_indexes
WHERE tablename = 'workspace_roles'
  AND indexname = 'idx_workspace_roles_system_unique';
