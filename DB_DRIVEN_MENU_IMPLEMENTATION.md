# Database-Driven Menu System Implementation

## Overview

This implementation replaces the hardcoded `MENU_CATEGORIES` with a proper database-driven menu system that provides complete flexibility for menu structure, permissions, and role-based visibility.

## Database Schema

### New Tables Created

1. **`menu_categories`** - Top-level menu categories (Home, Studio, Developer, Administration, Profile)
   - `id` - UUID primary key
   - `name` - Category identifier (e.g., "home", "studio")
   - `display_name` - User-friendly name (e.g., "Home", "Studio")
   - `icon` - Icon name for frontend
   - `sort_order` - Display order
   - `is_system_category` - Whether this is a system category
   - `workspace_id` - Optional workspace association for custom categories

2. **`menu_items`** - Individual menu items within categories
   - `id` - UUID primary key
   - `category_id` - Foreign key to menu_categories
   - `name` - Item identifier (e.g., "view_dashboard", "view_agents")
   - `display_name` - User-friendly name
   - `url_pattern` - API endpoint pattern
   - `route` - Frontend route
   - `icon` - Icon name
   - `sort_order` - Display order within category
   - `parent_id` - For nested menu items (optional)
   - `permission_id` - Link to MasterPermissionMenu
   - `is_active` - Whether item is visible

3. **`role_menu_item_mapping`** - Maps workspace roles to menu items
   - `workspace_role_id` - Foreign key to workspace_roles
   - `menu_item_id` - Foreign key to menu_items
   - `is_visible` - Whether item is visible to role
   - `is_enabled` - Whether item is enabled for role

4. **`workspace_menu_config`** - Workspace-specific menu customizations
   - `workspace_id` - Foreign key to workspaces
   - `config_type` - Type of configuration
   - `config_data` - JSON configuration data

## Key Features

### 1. Role-Based Menu Visibility
- **Platform Admin**: Sees all menu items
- **Consumer Admin**: Sees all items except sensitive admin functions
- **Workspace Admin**: Sees most items for their workspace
- **Workspace User**: Sees limited items based on permissions

### 2. Database-Driven Categories
- Categories are stored in `menu_categories` table
- Can be customized per workspace
- Support for custom categories beyond the standard 5

### 3. Permission Integration
- Menu items link to `MasterPermissionMenu` for permission-based visibility
- Role-based visibility through `RoleMenuItemMapping`
- Automatic permission checking for menu item access

### 4. Nested Menu Support
- Menu items can have parent-child relationships
- Supports complex menu hierarchies
- Frontend can render nested structures

### 5. Workspace Isolation
- Each workspace can have custom menu configurations
- Role mappings are workspace-specific
- Perfect multi-workspace isolation

## API Response Structure

### `/api/v1/users/me/menu` (Nested Structure)
```json
{
  "menu": [
    {
      "id": "cat_home",
      "name": "home",
      "display_name": "Home",
      "route": "/home",
      "icon": "LayoutDashboard",
      "children": [
        {
          "id": "uuid-of-dashboard-item",
          "name": "view_dashboard",
          "display_name": "Dashboard",
          "url_pattern": "/api/v1/dashboard",
          "route": "/dashboard",
          "icon": "LayoutDashboard",
          "parent_id": "cat_home",
          "display_order": 1,
          "children": []
        }
      ]
    }
  ]
}
```

### `/api/v1/users/me` (Flat Structure for Backward Compatibility)
```json
{
  "id": "user-uuid",
  "workspace_id": "workspace-uuid",
  "email": "user@example.com",
  "role": "workspace_admin",
  "menu_items": [
    {
      "id": "uuid-of-dashboard-item",
      "name": "view_dashboard",
      "display_name": "Dashboard",
      "url_pattern": "/api/v1/dashboard",
      "route": "/dashboard",
      "icon": "LayoutDashboard",
      "parent_id": null,
      "display_order": 1,
      "category": "home",
      "children": []
    }
  ]
}
```

## Implementation Files

### Backend Files
- `backend/models/menu.py` - Database models for menu system
- `backend/middleware/auth.py` - Updated menu functions (lines 348-420)
- `backend/seed_menu.py` - Seed script for initial menu data
- `backend/migrate_menu.py` - Migration script to create tables

### Frontend Files
- `frontend/src/lib/auth.ts` - Updated to use nested menu endpoint
- `frontend/src/components/layout/Sidebar.tsx` - Fixed TypeScript errors and menu structure handling

## Migration Process

1. **Create Tables**: Run `python backend/migrate_menu.py` to create new tables
2. **Seed Data**: The migration script automatically seeds initial menu structure
3. **Update Middleware**: The middleware now uses database queries instead of hardcoded categories
4. **Frontend Integration**: Frontend automatically adapts to nested structure

## Benefits

1. **Flexibility**: Menu structure can be changed without code deployment
2. **Multi-Workspace**: Each workspace can have custom menu configurations
3. **Permission-Based**: Menu visibility tied to user permissions
4. **Extensible**: Easy to add new categories, items, or customizations
5. **Maintainable**: No hardcoded menu logic in application code
6. **Scalable**: Supports complex nested menu hierarchies

## Usage Examples

### Adding a New Category
```sql
INSERT INTO menu_categories (name, display_name, icon, sort_order, is_system_category)
VALUES ('analytics', 'Analytics', 'BarChart', 6, true);
```

### Adding a New Menu Item
```sql
INSERT INTO menu_items (category_id, name, display_name, url_pattern, route, icon, sort_order)
VALUES (
  (SELECT id FROM menu_categories WHERE name = 'analytics'),
  'view_reports',
  'Reports',
  '/api/v1/analytics/reports',
  '/analytics/reports',
  'FileText',
  1
);
```

### Assigning Menu Item to Roles
```sql
INSERT INTO role_menu_item_mapping (workspace_role_id, menu_item_id, is_visible, is_enabled)
SELECT 
  wr.id,
  mi.id,
  true,
  true
FROM workspace_roles wr
CROSS JOIN menu_items mi
WHERE wr.is_system_role = true 
  AND wr.master_role_id = (SELECT id FROM master_roles WHERE name = 'workspace_admin')
  AND mi.name = 'view_reports';
```

## Security Considerations

1. **Role-Based Access**: Menu visibility controlled by role mappings
2. **Permission Checking**: Menu items linked to permissions for additional security
3. **Workspace Isolation**: Each workspace has separate role mappings
4. **Audit Trail**: All menu changes can be tracked through database logs

This implementation provides a robust, scalable, and secure menu system that is completely database-driven and supports the complex multi-workspace architecture of the Agent Builder platform.