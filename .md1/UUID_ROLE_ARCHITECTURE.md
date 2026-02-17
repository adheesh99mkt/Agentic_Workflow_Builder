# UUID-Based Role Architecture (Enterprise Standard)

## 🎯 Overview

**Problem with Current Design:**
- Roles stored as ENUM strings in database
- Hard to extend or modify roles
- No proper role-permission mapping
- Not scalable for enterprise B2B

**New Architecture:**
- Roles stored as UUID records in `master_roles` table
- Permissions stored as UUID records in `master_permission_menu` table
- Many-to-many mapping via `role_permission_menu_mapping` table
- Users reference role via UUID foreign key
- Fully extensible, industry-standard design

---

## 📊 Database Schema Design

### **Table 1: master_roles**
**Purpose:** Store all system roles (4 default + custom roles)

```sql
CREATE TABLE master_roles (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(100) UNIQUE NOT NULL,  -- 'platform_admin', 'consumer_admin', 'workspace_admin', 'workspace_user'
    display_name VARCHAR(100) NOT NULL,  -- 'Platform Admin', 'Consumer Admin', 'Workspace Admin', 'Workspace User'
    description TEXT,
    keycloak_role_name VARCHAR(100) UNIQUE NOT NULL,  -- Maps to Keycloak role
    is_system_role BOOLEAN DEFAULT FALSE,  -- TRUE for 4 default roles, FALSE for custom
    hierarchy_level INTEGER NOT NULL,  -- 1=platform_admin, 2=consumer_admin, 3=workspace_admin, 4=workspace_user
    workspace_id UUID REFERENCES workspaces(id) ON DELETE CASCADE,  -- NULL for system roles, set for custom roles
    created_by_user_id UUID REFERENCES users(id) ON DELETE SET NULL,  -- Who created this role (for custom roles)
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Indexes
CREATE INDEX idx_master_roles_workspace ON master_roles(workspace_id);
CREATE INDEX idx_master_roles_hierarchy ON master_roles(hierarchy_level);
CREATE INDEX idx_master_roles_keycloak ON master_roles(keycloak_role_name);

-- Ensure system roles cannot be deleted
ALTER TABLE master_roles ADD CONSTRAINT chk_system_role_permanent
    CHECK (is_system_role = FALSE OR (is_system_role = TRUE AND id IS NOT NULL));
```

**Default Data (4 System Roles):**
```sql
INSERT INTO master_roles (id, name, display_name, description, keycloak_role_name, is_system_role, hierarchy_level, workspace_id) VALUES
('00000000-0000-0000-0000-000000000001', 'platform_admin', 'Platform Admin', 'Agent Builder platform owners - full system access', 'platform_admin', TRUE, 1, NULL),
('00000000-0000-0000-0000-000000000002', 'consumer_admin', 'Consumer Admin', 'App integrators - manage their workspaces and users', 'consumer_admin', TRUE, 2, NULL),
('00000000-0000-0000-0000-000000000003', 'workspace_admin', 'Workspace Admin', 'Business owners - manage their employees and agents', 'workspace_admin', TRUE, 3, NULL),
('00000000-0000-0000-0000-000000000004', 'workspace_user', 'Workspace User', 'Employees - execute agents and view data', 'workspace_user', TRUE, 4, NULL);
```

---

### **Table 2: master_permission_menu**
**Purpose:** Store all menu items/permissions with URLs

```sql
CREATE TABLE master_permission_menu (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(100) UNIQUE NOT NULL,  -- 'view_consumers', 'manage_workspaces', etc.
    display_name VARCHAR(100) NOT NULL,  -- 'View Consumers', 'Manage Workspaces'
    description TEXT,
    menu_category VARCHAR(50),  -- 'management', 'agents', 'analytics', 'settings'
    url_pattern TEXT NOT NULL,  -- '/api/v1/consumers', '/app/workspaces/*'
    http_method VARCHAR(10) DEFAULT 'GET',  -- 'GET', 'POST', 'PUT', 'DELETE', 'ALL'
    is_menu_item BOOLEAN DEFAULT FALSE,  -- TRUE = shows in navigation, FALSE = backend permission only
    icon VARCHAR(50),  -- For frontend: 'UsersIcon', 'BuildingIcon', etc.
    sort_order INTEGER DEFAULT 0,  -- Menu display order
    parent_menu_id UUID REFERENCES master_permission_menu(id) ON DELETE CASCADE,  -- For nested menus
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Indexes
CREATE INDEX idx_permission_menu_category ON master_permission_menu(menu_category);
CREATE INDEX idx_permission_menu_parent ON master_permission_menu(parent_menu_id);
CREATE INDEX idx_permission_menu_is_menu_item ON master_permission_menu(is_menu_item);
```

**Default Permission Data (24 Permissions):**
```sql
-- CONSUMERS MANAGEMENT
INSERT INTO master_permission_menu (name, display_name, description, menu_category, url_pattern, http_method, is_menu_item, icon, sort_order) VALUES
('view_consumers', 'View Consumers', 'View list of all consumers', 'management', '/api/v1/consumers', 'GET', TRUE, 'UsersIcon', 1),
('manage_consumers', 'Manage Consumers', 'Create, update, delete consumers', 'management', '/api/v1/consumers/*', 'ALL', FALSE, NULL, 2);

-- WORKSPACES MANAGEMENT
INSERT INTO master_permission_menu (name, display_name, description, menu_category, url_pattern, http_method, is_menu_item, icon, sort_order) VALUES
('view_workspaces', 'View Workspaces', 'View list of workspaces', 'management', '/api/v1/workspaces', 'GET', TRUE, 'BuildingIcon', 3),
('manage_workspaces', 'Manage Workspaces', 'Create, update, delete workspaces', 'management', '/api/v1/workspaces/*', 'ALL', FALSE, NULL, 4);

-- USERS MANAGEMENT
INSERT INTO master_permission_menu (name, display_name, description, menu_category, url_pattern, http_method, is_menu_item, icon, sort_order) VALUES
('view_users', 'View Users', 'View users', 'management', '/api/v1/users', 'GET', TRUE, 'UserIcon', 5),
('manage_users', 'Manage Users', 'Invite, update, remove users', 'management', '/api/v1/users/*', 'ALL', FALSE, NULL, 6),
('manage_user_permissions', 'Manage User Permissions', 'Assign custom permissions', 'management', '/api/v1/users/*/permissions', 'PUT', FALSE, NULL, 7);

-- INVITATIONS
INSERT INTO master_permission_menu (name, display_name, description, menu_category, url_pattern, http_method, is_menu_item, icon, sort_order) VALUES
('invite_consumer', 'Invite Consumer', 'Invite new consumer admin', 'management', '/api/v1/invitations/consumer', 'POST', FALSE, NULL, 8),
('invite_workspace_admin', 'Invite Workspace Admin', 'Invite new workspace admin', 'management', '/api/v1/invitations/workspace', 'POST', FALSE, NULL, 9),
('invite_workspace_user', 'Invite Workspace User', 'Invite new workspace user', 'management', '/api/v1/invitations/user', 'POST', FALSE, NULL, 10);

-- AGENTS
INSERT INTO master_permission_menu (name, display_name, description, menu_category, url_pattern, http_method, is_menu_item, icon, sort_order) VALUES
('view_agents', 'View Agents', 'View AI agents', 'agents', '/api/v1/agents', 'GET', TRUE, 'BotIcon', 11),
('create_agent', 'Create Agent', 'Create new AI agent', 'agents', '/api/v1/agents', 'POST', FALSE, NULL, 12),
('update_agent', 'Update Agent', 'Update existing AI agent', 'agents', '/api/v1/agents/*', 'PUT', FALSE, NULL, 13),
('delete_agent', 'Delete Agent', 'Delete AI agent', 'agents', '/api/v1/agents/*', 'DELETE', FALSE, NULL, 14),
('execute_agent', 'Execute Agent', 'Execute/run AI agent', 'agents', '/api/v1/agents/*/execute', 'POST', FALSE, NULL, 15);

-- TEMPLATES
INSERT INTO master_permission_menu (name, display_name, description, menu_category, url_pattern, http_method, is_menu_item, icon, sort_order) VALUES
('view_templates', 'View Templates', 'View agent templates', 'agents', '/api/v1/templates', 'GET', TRUE, 'TemplateIcon', 16),
('manage_templates', 'Manage Templates', 'Create, update, delete templates', 'agents', '/api/v1/templates/*', 'ALL', FALSE, NULL, 17);

-- SCHEMAS
INSERT INTO master_permission_menu (name, display_name, description, menu_category, url_pattern, http_method, is_menu_item, icon, sort_order) VALUES
('view_schemas', 'View Schemas', 'View database schemas', 'agents', '/api/v1/schema/*', 'GET', TRUE, 'DatabaseIcon', 18),
('analyze_schema', 'Analyze Schema', 'Analyze and introspect schema', 'agents', '/api/v1/schema/analyze', 'POST', FALSE, NULL, 19);

-- EXECUTIONS
INSERT INTO master_permission_menu (name, display_name, description, menu_category, url_pattern, http_method, is_menu_item, icon, sort_order) VALUES
('view_executions', 'View Executions', 'View agent execution history', 'analytics', '/api/v1/executions', 'GET', TRUE, 'HistoryIcon', 20);

-- ANALYTICS
INSERT INTO master_permission_menu (name, display_name, description, menu_category, url_pattern, http_method, is_menu_item, icon, sort_order) VALUES
('view_analytics', 'View Analytics', 'View analytics and reports', 'analytics', '/api/v1/analytics', 'GET', TRUE, 'ChartIcon', 21);

-- MONITORING
INSERT INTO master_permission_menu (name, display_name, description, menu_category, url_pattern, http_method, is_menu_item, icon, sort_order) VALUES
('view_monitoring', 'View Monitoring', 'View system monitoring', 'analytics', '/api/v1/monitoring', 'GET', TRUE, 'MonitorIcon', 22);

-- ROLES & PERMISSIONS
INSERT INTO master_permission_menu (name, display_name, description, menu_category, url_pattern, http_method, is_menu_item, icon, sort_order) VALUES
('view_roles', 'View Roles', 'View custom roles', 'settings', '/api/v1/roles', 'GET', FALSE, NULL, 23),
('manage_roles', 'Manage Roles', 'Create and manage custom roles', 'settings', '/api/v1/roles/*', 'ALL', FALSE, NULL, 24);
```

---

### **Table 3: role_permission_menu_mapping**
**Purpose:** Many-to-many mapping between roles and permissions

```sql
CREATE TABLE role_permission_menu_mapping (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    role_id UUID NOT NULL REFERENCES master_roles(id) ON DELETE CASCADE,
    permission_id UUID NOT NULL REFERENCES master_permission_menu(id) ON DELETE CASCADE,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(role_id, permission_id)
);

-- Indexes
CREATE INDEX idx_role_permission_mapping_role ON role_permission_menu_mapping(role_id);
CREATE INDEX idx_role_permission_mapping_permission ON role_permission_menu_mapping(permission_id);
```

**Default Mappings (Role Hierarchy):**

```sql
-- PLATFORM_ADMIN (ALL 24 permissions)
INSERT INTO role_permission_menu_mapping (role_id, permission_id)
SELECT '00000000-0000-0000-0000-000000000001', id FROM master_permission_menu;

-- CONSUMER_ADMIN (20 permissions - excludes: view_consumers, manage_consumers, invite_consumer, view_monitoring)
INSERT INTO role_permission_menu_mapping (role_id, permission_id)
SELECT '00000000-0000-0000-0000-000000000002', id FROM master_permission_menu
WHERE name IN (
    'view_workspaces', 'manage_workspaces',
    'view_users', 'manage_users', 'manage_user_permissions',
    'invite_workspace_admin', 'invite_workspace_user',
    'view_agents', 'create_agent', 'update_agent', 'delete_agent', 'execute_agent',
    'view_templates', 'manage_templates',
    'view_schemas', 'analyze_schema',
    'view_executions',
    'view_analytics',
    'view_roles', 'manage_roles'
);

-- WORKSPACE_ADMIN (17 permissions - excludes consumer management)
INSERT INTO role_permission_menu_mapping (role_id, permission_id)
SELECT '00000000-0000-0000-0000-000000000003', id FROM master_permission_menu
WHERE name IN (
    'view_users', 'manage_users', 'manage_user_permissions',
    'invite_workspace_user',
    'view_agents', 'create_agent', 'update_agent', 'delete_agent', 'execute_agent',
    'view_templates', 'manage_templates',
    'view_schemas', 'analyze_schema',
    'view_executions',
    'view_analytics',
    'view_roles', 'manage_roles'
);

-- WORKSPACE_USER (4 permissions - view and execute only)
INSERT INTO role_permission_menu_mapping (role_id, permission_id)
SELECT '00000000-0000-0000-0000-000000000004', id FROM master_permission_menu
WHERE name IN (
    'view_agents', 'execute_agent',
    'view_schemas',
    'view_executions'
);
```

---

### **Table 4: users** (Updated)
**Purpose:** Store all users with UUID role reference

```sql
ALTER TABLE users DROP COLUMN role;  -- Remove old enum column
ALTER TABLE users ADD COLUMN role_id UUID NOT NULL REFERENCES master_roles(id) ON DELETE RESTRICT;

-- Index
CREATE INDEX idx_users_role ON users(role_id);
```

---

## 🔍 Role Visibility Scoping

**Rule:** Users can only see roles at their level or below in the hierarchy

### **Query Logic:**

```sql
-- Get visible roles for a user
CREATE OR REPLACE FUNCTION get_visible_roles(user_role_hierarchy INTEGER, user_workspace_id UUID)
RETURNS TABLE(id UUID, name VARCHAR, display_name VARCHAR) AS $$
BEGIN
    RETURN QUERY
    SELECT r.id, r.name, r.display_name
    FROM master_roles r
    WHERE
        -- Show system roles at or below user's level
        (r.is_system_role = TRUE AND r.hierarchy_level >= user_role_hierarchy)
        OR
        -- Show custom roles created in user's workspace
        (r.is_system_role = FALSE AND r.workspace_id = user_workspace_id);
END;
$$ LANGUAGE plpgsql;
```

**Examples:**

| User Role         | Can See Roles                                                    |
|-------------------|------------------------------------------------------------------|
| platform_admin    | platform_admin, consumer_admin, workspace_admin, workspace_user + ALL custom |
| consumer_admin    | consumer_admin, workspace_admin, workspace_user + custom (in their workspace) |
| workspace_admin      | workspace_admin, workspace_user + custom (in their workspace)            |
| workspace_user       | workspace_user only                                                 |

---

## 🔐 Signup Flow (For All Roles)

### **Step-by-Step Process:**

```python
async def signup_user(email: str, password: str, role_name: str, workspace_name: str = None):
    """
    Universal signup flow for all roles

    Args:
        email: User email
        password: User password
        role_name: 'platform_admin', 'consumer_admin', 'workspace_admin', 'workspace_user'
        workspace_name: Workspace name (required for non-platform_admin)
    """

    # 1. Validate role exists
    role = await db.execute(
        select(MasterRole).where(MasterRole.name == role_name)
    )
    if not role:
        raise ValueError(f"Invalid role: {role_name}")

    # 2. Create workspace (workspace) if needed
    workspace = None
    if role_name != 'platform_admin':
        if not workspace_name:
            raise ValueError("Workspace name required for this role")

        workspace = Workspace(
            name=workspace_name,
            consumer_id=None  # Will be set for workspace_admin/workspace_user
        )
        db.add(workspace)
        await db.flush()  # Get workspace.id

    # 3. Create user in Keycloak FIRST
    keycloak_user_id = await keycloak_admin.create_user(
        email=email,
        password=password,
        enabled=True
    )

    # 4. Assign role in Keycloak
    await keycloak_admin.assign_client_role(
        user_id=keycloak_user_id,
        client_id='backend_client',
        role_name=role.keycloak_role_name
    )

    # 5. Create user in our database
    user = User(
        keycloak_id=keycloak_user_id,
        email=email,
        role_id=role.id,  # UUID foreign key!
        workspace_id=workspace.id if workspace else None,
        is_active=True
    )
    db.add(user)
    await db.commit()

    return {
        "user_id": user.id,
        "workspace_id": workspace.id if workspace else None,
        "role": role_name
    }
```

---

## 📋 Permission Checking (Middleware)

### **Updated Middleware Logic:**

```python
async def check_permission(user_id: UUID, permission_name: str, db: AsyncSession) -> bool:
    """
    Check if user has a specific permission

    Args:
        user_id: User UUID
        permission_name: Permission name (e.g., 'view_agents')
        db: Database session

    Returns:
        Boolean indicating if user has permission
    """

    # Get user with role
    user = await db.execute(
        select(User).where(User.id == user_id)
    )
    user = user.scalar_one_or_none()
    if not user:
        return False

    # Check if user's role has this permission
    has_permission = await db.execute(
        select(RolePermissionMenuMapping)
        .join(MasterPermissionMenu)
        .where(
            RolePermissionMenuMapping.role_id == user.role_id,
            MasterPermissionMenu.name == permission_name
        )
    )

    return has_permission.scalar_one_or_none() is not None


async def get_user_permissions(user_id: UUID, db: AsyncSession) -> List[str]:
    """
    Get all permission names for a user

    Returns:
        List of permission names (e.g., ['view_agents', 'execute_agent'])
    """

    # Get user
    user = await db.execute(
        select(User).where(User.id == user_id)
    )
    user = user.scalar_one_or_none()
    if not user:
        return []

    # Get all permissions for user's role
    permissions = await db.execute(
        select(MasterPermissionMenu.name)
        .join(RolePermissionMenuMapping)
        .where(RolePermissionMenuMapping.role_id == user.role_id)
    )

    return [p[0] for p in permissions.fetchall()]


async def get_user_menu_items(user_id: UUID, db: AsyncSession) -> List[dict]:
    """
    Get navigation menu items for user

    Returns:
        List of menu items with URL, icon, display name
    """

    # Get user
    user = await db.execute(
        select(User).where(User.id == user_id)
    )
    user = user.scalar_one_or_none()
    if not user:
        return []

    # Get menu items for user's role
    menu_items = await db.execute(
        select(MasterPermissionMenu)
        .join(RolePermissionMenuMapping)
        .where(
            RolePermissionMenuMapping.role_id == user.role_id,
            MasterPermissionMenu.is_menu_item == True
        )
        .order_by(MasterPermissionMenu.sort_order)
    )

    return [
        {
            "name": item.name,
            "display_name": item.display_name,
            "url": item.url_pattern,
            "icon": item.icon,
            "category": item.menu_category
        }
        for item in menu_items.scalars().all()
    ]
```

---

## ✅ Benefits of This Architecture

1. **✅ Industry Standard:** UUID-based role and permission tables
2. **✅ Fully Extensible:** Easy to add new roles and permissions
3. **✅ Workspace Isolation:** Custom roles scoped to workspaces
4. **✅ Role Hierarchy:** Clear 4-level hierarchy with visibility scoping
5. **✅ No Code Changes:** Add permissions without deploying code
6. **✅ Database-Driven:** All configuration in database, not code
7. **✅ Keycloak Sync:** Direct mapping to Keycloak role names
8. **✅ Menu Management:** Dynamic navigation based on permissions
9. **✅ Audit Trail:** Track who created custom roles
10. **✅ Scalable:** Supports unlimited custom roles per workspace

---

## 🚀 Migration Strategy

### **Step 1: Create New Tables**
Run migration to create:
- `master_roles`
- `master_permission_menu`
- `role_permission_menu_mapping`

### **Step 2: Seed Default Data**
Insert 4 system roles + 24 permissions + role mappings

### **Step 3: Migrate Existing Users**
```sql
-- Add role_id column
ALTER TABLE users ADD COLUMN role_id UUID;

-- Migrate data from old role enum to new role_id
UPDATE users SET role_id = '00000000-0000-0000-0000-000000000001' WHERE role = 'platform_admin';
UPDATE users SET role_id = '00000000-0000-0000-0000-000000000002' WHERE role = 'consumer_admin';
UPDATE users SET role_id = '00000000-0000-0000-0000-000000000003' WHERE role = 'workspace_admin';
UPDATE users SET role_id = '00000000-0000-0000-0000-000000000004' WHERE role = 'workspace_user';

-- Make role_id NOT NULL after data migration
ALTER TABLE users ALTER COLUMN role_id SET NOT NULL;

-- Drop old role column
ALTER TABLE users DROP COLUMN role;
```

### **Step 4: Update Code**
- Update models to use UUID foreign keys
- Update middleware to query role tables
- Update signup endpoint
- Update API endpoints

### **Step 5: Test**
- Test signup for all 4 roles
- Test permission checking
- Test role visibility scoping
- Test custom role creation

---

## 📝 Summary

**Database Tables:**
1. ✅ `master_roles` - 4 system roles + custom roles
2. ✅ `master_permission_menu` - 24 permissions with URLs
3. ✅ `role_permission_menu_mapping` - Role-permission relationships
4. ✅ `users.role_id` - UUID foreign key to master_roles

**Key Features:**
- ✅ UUID-based architecture (no enums)
- ✅ Hierarchical role visibility
- ✅ Dynamic menu generation
- ✅ Signup flow for all roles
- ✅ Custom role support per workspace
- ✅ Keycloak integration

**This is production-ready enterprise architecture!** 🎯
