# Workspace-Based Role Architecture (Final Design)

## 🎯 Problem Statement

**Issue with previous design:**
- Custom roles created in `master_roles` were visible to ALL workspaces
- Example: If Workspace A creates "Sales Manager" role, it appears in Workspace B's role list
- **Violation of multi-workspace isolation**

**Solution:**
- `master_roles`: Only 4 system roles (truly global, shared template)
- `workspace_roles`: Per-workspace role instances (references system roles + workspace-specific custom roles)
- Users reference `workspace_role_id`, not `master_role_id`

---

## 📊 Database Schema

### **Table 1: master_roles (System Roles ONLY)**
**Purpose:** Define the 4 system roles as templates (global, shared)

```sql
CREATE TABLE master_roles (
    id UUID PRIMARY KEY,
    name VARCHAR(100) UNIQUE NOT NULL,  -- 'platform_admin', 'consumer_admin', 'workspace_admin', 'workspace_user'
    display_name VARCHAR(100) NOT NULL,
    description TEXT,
    keycloak_role_name VARCHAR(100) UNIQUE NOT NULL,
    is_system_role BOOLEAN DEFAULT TRUE,  -- Always TRUE
    hierarchy_level INTEGER NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Only 4 rows ever exist in this table
INSERT INTO master_roles (id, name, display_name, keycloak_role_name, hierarchy_level) VALUES
('00000000-0000-0000-0000-000000000001', 'platform_admin', 'Platform Admin', 'platform_admin', 1),
('00000000-0000-0000-0000-000000000002', 'consumer_admin', 'Consumer Admin', 'consumer_admin', 2),
('00000000-0000-0000-0000-000000000003', 'workspace_admin', 'Workspace Admin', 'workspace_admin', 3),
('00000000-0000-0000-0000-000000000004', 'workspace_user', 'Workspace User', 'workspace_user', 4);
```

---

### **Table 2: workspace_roles (Per-Workspace Roles)**
**Purpose:** Each workspace has its own role instances

```sql
CREATE TABLE workspace_roles (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    workspace_id UUID NOT NULL REFERENCES workspaces(id) ON DELETE CASCADE,

    -- For system roles: references master_roles
    master_role_id UUID REFERENCES master_roles(id) ON DELETE RESTRICT,

    -- For custom roles: custom name and description
    custom_role_name VARCHAR(100),
    custom_role_description TEXT,

    -- Metadata
    is_system_role BOOLEAN DEFAULT FALSE,
    created_by_user_id UUID REFERENCES users(id) ON DELETE SET NULL,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),

    -- Constraints: Either master_role_id OR custom_role_name must be set
    CONSTRAINT chk_role_type CHECK (
        (master_role_id IS NOT NULL AND custom_role_name IS NULL) OR
        (master_role_id IS NULL AND custom_role_name IS NOT NULL)
    ),

    -- One workspace_role per workspace per master_role
    UNIQUE(workspace_id, master_role_id),

    -- One custom role name per workspace (allows different workspaces to have same custom name)
    UNIQUE(workspace_id, custom_role_name)
);

CREATE INDEX idx_workspace_roles_workspace ON workspace_roles(workspace_id);
CREATE INDEX idx_workspace_roles_master ON workspace_roles(master_role_id);
```

**Example Data:**

```sql
-- Workspace A (ICAP)
INSERT INTO workspace_roles (workspace_id, master_role_id, is_system_role) VALUES
('uuid-workspace-a', '00000000-0000-0000-0000-000000000001', TRUE),  -- platform_admin
('uuid-workspace-a', '00000000-0000-0000-0000-000000000002', TRUE),  -- consumer_admin
('uuid-workspace-a', '00000000-0000-0000-0000-000000000003', TRUE),  -- workspace_admin
('uuid-workspace-a', '00000000-0000-0000-0000-000000000004', TRUE);  -- workspace_user

-- Custom role for Workspace A
INSERT INTO workspace_roles (workspace_id, custom_role_name, custom_role_description, is_system_role) VALUES
('uuid-workspace-a', 'Sales Manager', 'Manages sales team', FALSE);

-- Workspace B (Restaurant)
INSERT INTO workspace_roles (workspace_id, master_role_id, is_system_role) VALUES
('uuid-workspace-b', '00000000-0000-0000-0000-000000000001', TRUE),  -- platform_admin
('uuid-workspace-b', '00000000-0000-0000-0000-000000000002', TRUE),  -- consumer_admin
('uuid-workspace-b', '00000000-0000-0000-0000-000000000003', TRUE),  -- workspace_admin
('uuid-workspace-b', '00000000-0000-0000-0000-000000000004', TRUE);  -- workspace_user

-- Custom role for Workspace B (different from A!)
INSERT INTO workspace_roles (workspace_id, custom_role_name, custom_role_description, is_system_role) VALUES
('uuid-workspace-b', 'Chef', 'Kitchen staff', FALSE);
```

---

### **Table 3: users (Updated)**
**Purpose:** Users reference workspace_role_id

```sql
ALTER TABLE users DROP COLUMN role_id;  -- Old column
ALTER TABLE users ADD COLUMN workspace_role_id UUID NOT NULL
    REFERENCES workspace_roles(id) ON DELETE RESTRICT;

CREATE INDEX idx_users_workspace_role ON users(workspace_role_id);
```

---

### **Table 4: role_permission_menu_mapping (Updated)**
**Purpose:** Maps workspace_role_id to permissions

```sql
ALTER TABLE role_permission_menu_mapping
    RENAME COLUMN role_id TO workspace_role_id;

-- Now maps workspace_role_id → permission_id
```

---

## 🔄 Data Flow

### **Scenario 1: User Signup (Consumer Admin)**

```python
# 1. Create workspace
workspace = Workspace(name="ICAP Systems", slug="icap")
db.add(workspace)
await db.flush()

# 2. Create workspace_roles for this workspace (4 system roles)
for master_role_id in [platform_admin, consumer_admin, workspace_admin, workspace_user]:
    workspace_role = WorkspaceRole(
        workspace_id=workspace.id,
        master_role_id=master_role_id,
        is_system_role=True
    )
    db.add(workspace_role)
await db.flush()

# 3. Get workspace_role for consumer_admin
consumer_workspace_role = await db.execute(
    select(WorkspaceRole).where(
        WorkspaceRole.workspace_id == workspace.id,
        WorkspaceRole.master_role_id == CONSUMER_ADMIN_ID
    )
)

# 4. Create user with workspace_role_id
user = User(
    email="admin@icap.com",
    workspace_role_id=consumer_workspace_role.id,  # Not master_role_id!
    workspace_id=workspace.id
)
```

---

### **Scenario 2: Create Custom Role (Workspace Admin)**

```python
# Workspace Admin creates "Sales Manager" role in their workspace
custom_role = WorkspaceRole(
    workspace_id=current_user.workspace_id,
    custom_role_name="Sales Manager",
    custom_role_description="Manages sales team",
    is_system_role=False,
    created_by_user_id=current_user.id
)
db.add(custom_role)
await db.commit()

# Assign permissions to custom role
permissions_to_assign = ["view_agents", "execute_agent", "view_executions"]
for perm_name in permissions_to_assign:
    perm = await get_permission_by_name(perm_name)
    mapping = RolePermissionMenuMapping(
        workspace_role_id=custom_role.id,
        permission_id=perm.id
    )
    db.add(mapping)
await db.commit()
```

---

### **Scenario 3: Check User Permissions**

```python
async def get_user_permissions(user_id: str, db: AsyncSession) -> List[str]:
    # Get user
    user = await db.get(User, user_id)

    # Get workspace_role
    workspace_role = await db.get(WorkspaceRole, user.workspace_role_id)

    # If system role, get master_role info
    if workspace_role.master_role_id:
        master_role = await db.get(MasterRole, workspace_role.master_role_id)

        # Platform admin has all permissions
        if master_role.name == "platform_admin":
            return ["*"]

    # Get permissions from workspace_role
    permissions = await db.execute(
        select(MasterPermissionMenu.name)
        .join(RolePermissionMenuMapping)
        .where(RolePermissionMenuMapping.workspace_role_id == workspace_role.id)
    )

    return [p[0] for p in permissions.fetchall()]
```

---

### **Scenario 4: List Roles (Workspace-Specific)**

```python
async def list_workspace_roles(workspace_id: UUID, db: AsyncSession) -> List[WorkspaceRole]:
    """
    List all roles in a workspace (system + custom).
    This is workspace-specific - users only see roles in their workspace.
    """
    roles = await db.execute(
        select(WorkspaceRole)
        .where(WorkspaceRole.workspace_id == workspace_id)
        .order_by(WorkspaceRole.is_system_role.desc())  # System roles first
    )

    return roles.scalars().all()
```

**Result for Workspace A:**
- Platform Admin (system)
- Consumer Admin (system)
- Workspace Admin (system)
- Workspace User (system)
- Sales Manager (custom)

**Result for Workspace B:**
- Platform Admin (system)
- Consumer Admin (system)
- Workspace Admin (system)
- Workspace User (system)
- Chef (custom)

✅ **Perfect isolation!** Workspace A cannot see "Chef" role from Workspace B.

---

## 🔐 Role Visibility Rules

### **Platform Admin**
- Can see ALL workspace_roles across ALL workspaces
- Query: `SELECT * FROM workspace_roles`

### **Consumer Admin**
- Can see workspace_roles in THEIR workspace only
- Query: `SELECT * FROM workspace_roles WHERE workspace_id = {their_workspace_id}`

### **Workspace Admin**
- Can see workspace_roles in THEIR workspace only
- Query: `SELECT * FROM workspace_roles WHERE workspace_id = {their_workspace_id}`

### **Workspace User**
- Can see workspace_roles in THEIR workspace only
- Query: `SELECT * FROM workspace_roles WHERE workspace_id = {their_workspace_id}`

---

## ✅ Benefits of Workspace-Based Architecture

1. **✅ Perfect Multi-Workspace Isolation**
   - Custom roles in Workspace A are invisible to Workspace B
   - No data leakage between workspaces

2. **✅ System Roles as Templates**
   - 4 system roles defined once in `master_roles`
   - Each workspace references them via `workspace_roles`
   - Easy to update system role definitions globally

3. **✅ Flexible Permission Management**
   - Each workspace can customize permissions per role
   - Workspace A's "Workspace Admin" can have different permissions than Workspace B's
   - Supports multi-tier pricing (different workspaces = different features)

4. **✅ Scalable for B2B SaaS**
   - Industry standard pattern for multi-workspace SaaS
   - Supports unlimited custom roles per workspace
   - No cross-workspace contamination

5. **✅ Keycloak Integration**
   - System roles map to Keycloak client roles
   - Custom roles tracked in database only
   - Users get Keycloak role + workspace_role_id in DB

---

## 🚀 Migration Summary

### **What Changed:**

**Before (Issue):**
```
master_roles
├── platform_admin (system)
├── consumer_admin (system)
├── workspace_admin (system)
├── workspace_user (system)
├── Sales Manager (custom - visible to ALL!) ❌
└── Chef (custom - visible to ALL!) ❌

users.role_id → master_roles.id
```

**After (Fixed):**
```
master_roles (global templates)
├── platform_admin
├── consumer_admin
├── workspace_admin
└── workspace_user

workspace_roles (Workspace A)
├── platform_admin (ref → master)
├── consumer_admin (ref → master)
├── workspace_admin (ref → master)
├── workspace_user (ref → master)
└── Sales Manager (custom - Workspace A only) ✅

workspace_roles (Workspace B)
├── platform_admin (ref → master)
├── consumer_admin (ref → master)
├── workspace_admin (ref → master)
├── workspace_user (ref → master)
└── Chef (custom - Workspace B only) ✅

users.workspace_role_id → workspace_roles.id
```

---

## 📋 API Updates Required

### **Endpoint Changes:**

1. **GET /roles/master-roles** → **GET /roles/workspace-roles**
   - Returns workspace-specific roles only
   - Query: `workspace_roles WHERE workspace_id = {current_user.workspace_id}`

2. **POST /roles/custom**
   - Creates custom role in `workspace_roles`
   - Sets `workspace_id` from current user
   - Sets `is_system_role = FALSE`

3. **GET /roles/permissions/me**
   - Queries permissions from `workspace_role_id`
   - No changes needed (works with workspace_role_id)

4. **POST /auth/signup**
   - After creating workspace, create 4 workspace_roles
   - Assign user to appropriate workspace_role_id

---

## 🎯 Summary

**This is the CORRECT and PRODUCTION-READY architecture!**

✅ **Multi-workspace isolation** - Custom roles are workspace-specific
✅ **System roles as templates** - Defined once, referenced by all
✅ **Flexible permissions** - Each workspace can customize
✅ **Scalable** - Industry standard B2B SaaS pattern
✅ **Keycloak compatible** - System roles map to Keycloak

**Next: Run migration and update models/middleware!** 🚀
