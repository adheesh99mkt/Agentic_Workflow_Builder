# Workspace Role Mapping - Complete Guide

## Overview

When adding users to an organization (workspace), the system maps between **custom roles** and **system roles** using the `workspace_roles` table. This document explains how this mapping works.

---

## Architecture

### Tables Involved

```
master_roles (System-wide role templates)
    ↓
workspace_roles (Workspace-specific role instances)
    ↓
users (Individual user assignments)
```

### Key Concepts

1. **Master Roles**: System-wide role templates
   - `platform_admin`, `consumer_admin`, `workspace_admin`, `workspace_user`
   - Defined once, never modified
   - Have hierarchy levels

2. **Workspace Roles**: Workspace-specific role instances
   - Every workspace gets 4 system workspace_roles (one for each master_role)
   - Workspaces can create unlimited custom workspace_roles
   - Each workspace_role links to a master_role via `master_role_id`

3. **Custom Roles**: User-created roles
   - Stored as `workspace_roles` with `is_system_role = False`
   - Have `custom_role_name` and `custom_role_description`
   - Based on a master_role (`master_role_id`)

---

## How User Invite Handles Role Mapping

### Scenario 1: Inviting User with System Role

**Request:**
```json
{
  "email": "user@example.com",
  "role": "workspace_user",
  "custom_role_id": null
}
```

**Backend Logic:**
```python
# 1. User provides: role = "workspace_user"
# 2. System looks up the master_role for "workspace_user"
master_role = await db.execute(
    select(MasterRole).where(MasterRole.name == "workspace_user")
)

# 3. Find the system workspace_role for this workspace + master_role
workspace_role = await db.execute(
    select(WorkspaceRole)
    .where(
        WorkspaceRole.workspace_id == current_workspace_id,
        WorkspaceRole.master_role_id == master_role.id,
        WorkspaceRole.is_system_role == True  # System role
    )
)

# 4. Assign user to this workspace_role
new_user = User(
    workspace_role_id=workspace_role.id,  # Required
    role_id=master_role.id,  # For backwards compatibility
    role="workspace_user",  # Legacy enum
    ...
)
```

**Result:**
- User is assigned to the **system workspace_role** for `workspace_user` in this workspace
- User inherits all permissions from the system role
- Every workspace has the same 4 system workspace_roles

---

### Scenario 2: Inviting User with Custom Role

**Request:**
```json
{
  "email": "user@example.com",
  "role": "workspace_user",  // Base role (fallback)
  "custom_role_id": "0c55c7c8-be36-4c67-86c6-cfc1f29346ad"
}
```

**Backend Logic:**
```python
# 1. User provides: custom_role_id
# 2. System looks up the custom workspace_role
workspace_role = await db.execute(
    select(WorkspaceRole)
    .where(
        WorkspaceRole.id == custom_role_id,
        WorkspaceRole.workspace_id == current_workspace_id,
        WorkspaceRole.is_system_role == False  # Custom role
    )
)

# 3. Get the base master_role for backwards compatibility
master_role_id = workspace_role.master_role_id

# 4. Assign user to this custom workspace_role
new_user = User(
    workspace_role_id=workspace_role.id,  # Custom role
    role_id=master_role_id,  # Base master_role
    custom_role_id=custom_role_id,  # Legacy field
    ...
)
```

**Result:**
- User is assigned to the **custom workspace_role** in this workspace
- User inherits permissions defined in the custom role
- Custom role is based on a master_role (e.g., workspace_user)

---

## Database Structure Example

### Master Roles (Global)
```
id                                  | name            | hierarchy_level
------------------------------------|-----------------|----------------
a1b2c3d4-...                        | platform_admin  | 1
b2c3d4e5-...                        | consumer_admin  | 2
c3d4e5f6-...                        | workspace_admin    | 3
d4e5f6g7-...                        | workspace_user     | 4
```

### Workspace Roles for Workspace A
```
id                 | workspace_id | master_role_id | is_system_role | custom_role_name
-------------------|-----------|----------------|----------------|------------------
ws-role-1          | workspace-A  | a1b2c3d4-...   | TRUE           | NULL (system)
ws-role-2          | workspace-A  | b2c3d4e5-...   | TRUE           | NULL (system)
ws-role-3          | workspace-A  | c3d4e5f6-...   | TRUE           | NULL (system)
ws-role-4          | workspace-A  | d4e5f6g7-...   | TRUE           | NULL (system)
ws-role-5-custom   | workspace-A  | d4e5f6g7-...   | FALSE          | "Sales Manager"
ws-role-6-custom   | workspace-A  | c3d4e5f6-...   | FALSE          | "Finance Lead"
```

### Workspace Roles for Workspace B
```
id                 | workspace_id | master_role_id | is_system_role | custom_role_name
-------------------|-----------|----------------|----------------|------------------
ws-role-7          | workspace-B  | a1b2c3d4-...   | TRUE           | NULL (system)
ws-role-8          | workspace-B  | b2c3d4e5-...   | TRUE           | NULL (system)
ws-role-9          | workspace-B  | c3d4e5f6-...   | TRUE           | NULL (system)
ws-role-10         | workspace-B  | d4e5f6g7-...   | TRUE           | NULL (system)
ws-role-11-custom  | workspace-B  | d4e5f6g7-...   | FALSE          | "Engineer"
```

### Users Table
```
id      | email              | workspace_id | workspace_role_id | role_id      | custom_role_id
--------|--------------------|-----------|--------------------|--------------|----------------
user-1  | admin@workspaceA.com  | workspace-A  | ws-role-3          | c3d4e5f6-... | NULL
user-2  | john@workspaceA.com   | workspace-A  | ws-role-5-custom   | d4e5f6g7-... | ws-role-5-custom
user-3  | jane@workspaceB.com   | workspace-B  | ws-role-10         | d4e5f6g7-... | NULL
user-4  | bob@workspaceB.com    | workspace-B  | ws-role-11-custom  | d4e5f6g7-... | ws-role-11-custom
```

**Explanation:**
- **user-1**: Workspace A admin (system role)
- **user-2**: Workspace A "Sales Manager" (custom role based on workspace_user)
- **user-3**: Workspace B regular user (system role)
- **user-4**: Workspace B "Engineer" (custom role based on workspace_user)

---

## Permission Resolution

When a user logs in, the system resolves their permissions:

### For System Role Users
```python
# Get user's workspace_role
workspace_role = user.workspace_role  # ws-role-4 (workspace_user)

# Get permissions mapped to this workspace_role
permissions = db.execute(
    select(MasterPermissionMenu)
    .join(RolePermissionMenuMapping)
    .where(RolePermissionMenuMapping.workspace_role_id == workspace_role.id)
)

# Returns: ["Dashboard", "Agents", "Executions", "Schema"]
```

### For Custom Role Users
```python
# Get user's custom workspace_role
workspace_role = user.workspace_role  # ws-role-5-custom ("Sales Manager")

# Get permissions mapped to this custom workspace_role
permissions = db.execute(
    select(MasterPermissionMenu)
    .join(RolePermissionMenuMapping)
    .where(RolePermissionMenuMapping.workspace_role_id == workspace_role.id)
)

# Returns: ["Dashboard", "Agents", "Executions", "Schema", "Reports", "Analytics"]
# (Custom role has additional permissions beyond base workspace_user)
```

---

## Custom Role Creation Flow

### Step 1: Admin Creates Custom Role

**Request to `POST /api/v1/roles/custom`:**
```json
{
  "name": "Sales Manager",
  "description": "Manages sales team and reports",
  "base_role_id": "d4e5f6g7-...",  // workspace_user master_role UUID
  "permission_ids": [
    "perm-uuid-1",  // Dashboard
    "perm-uuid-2",  // Agents
    "perm-uuid-5",  // Reports
    "perm-uuid-6"   // Analytics
  ]
}
```

**Backend Creates:**
```python
# 1. Create custom workspace_role
custom_ws_role = WorkspaceRole(
    workspace_id=current_workspace_id,
    master_role_id=base_role_id,  # d4e5f6g7-... (workspace_user)
    custom_role_name="Sales Manager",
    custom_role_description="Manages sales team and reports",
    is_system_role=False,
    created_by_user_id=current_user.id
)

# 2. Create permission mappings
for perm_id in permission_ids:
    mapping = RolePermissionMenuMapping(
        workspace_role_id=custom_ws_role.id,
        permission_id=perm_id
    )
```

### Step 2: Admin Invites User with Custom Role

**Request to `POST /api/v1/users/invite`:**
```json
{
  "email": "john@example.com",
  "role": "workspace_user",  // Fallback base role
  "custom_role_id": "ws-role-5-custom"  // Custom role UUID
}
```

**Backend Assigns:**
```python
new_user = User(
    email="john@example.com",
    workspace_id=current_workspace_id,
    workspace_role_id="ws-role-5-custom",  # Custom role
    role_id="d4e5f6g7-...",  // Base master_role (workspace_user)
    custom_role_id="ws-role-5-custom",  // Legacy field
    ...
)
```

---

## Frontend Flow

### `/roles` Page (Role Management)

**GET `/api/v1/roles/`** → Returns custom workspace_roles for current workspace
```json
[
  {
    "id": "ws-role-5-custom",
    "name": "Sales Manager",
    "description": "Manages sales team and reports",
    "permissions": ["Dashboard", "Agents", "Reports", "Analytics"]
  },
  {
    "id": "ws-role-6-custom",
    "name": "Finance Lead",
    "description": "Manages financial reports",
    "permissions": ["Dashboard", "Reports", "Analytics", "Database"]
  }
]
```

### `/users` Page (User Invite)

**When inviting a user:**
1. Admin selects a role from dropdown:
   - System roles: "Workspace Admin", "Workspace User"
   - Custom roles: "Sales Manager", "Finance Lead"

2. If system role selected:
   ```json
   {
     "email": "user@example.com",
     "role": "workspace_user",
     "custom_role_id": null
   }
   ```

3. If custom role selected:
   ```json
   {
     "email": "user@example.com",
     "role": "workspace_user",  // Base role (ignored)
     "custom_role_id": "ws-role-5-custom"
   }
   ```

---

## Key Points

### ✅ Correct Understanding

1. **Every workspace has 4 system workspace_roles**
   - One for each master_role (platform_admin, consumer_admin, workspace_admin, workspace_user)
   - Created when workspace is created
   - Cannot be deleted or modified

2. **Custom roles are workspace_roles with `is_system_role = False`**
   - Workspace-specific
   - Based on a master_role
   - Can be created, updated, deleted by admins

3. **User assignment uses `workspace_role_id`**
   - Points to either system or custom workspace_role
   - Determines user's permissions
   - Workspace-scoped

4. **Permission resolution is workspace-based**
   - `role_permission_menu_mapping.workspace_role_id` → `workspace_roles.id`
   - `role_permission_menu_mapping.permission_id` → `master_permission_menu.id`

### ❌ Common Misconceptions

1. **"Custom roles are stored in a separate table"**
   - WRONG: Both system and custom roles are in `workspace_roles`
   - Differentiated by `is_system_role` flag

2. **"role_id and workspace_role_id are the same"**
   - WRONG: `role_id` points to `master_roles` (legacy)
   - `workspace_role_id` points to `workspace_roles` (current)

3. **"Custom roles don't have a master_role"**
   - WRONG: Every workspace_role has a `master_role_id`
   - Custom roles inherit hierarchy from their base master_role

---

## Testing Scenarios

### Test 1: Invite User with System Role
```bash
# As workspace_admin
POST /api/v1/users/invite
{
  "email": "test@example.com",
  "role": "workspace_user",
  "custom_role_id": null
}

# Expected:
# - User created with workspace_role_id pointing to system workspace_user workspace_role
# - User has standard workspace_user permissions
```

### Test 2: Create Custom Role
```bash
# As workspace_admin
POST /api/v1/roles/custom
{
  "name": "Sales Manager",
  "description": "Manages sales",
  "base_role_id": "d4e5f6g7-...",  # workspace_user
  "permission_ids": ["perm-1", "perm-2", "perm-5"]
}

# Expected:
# - New workspace_role created with is_system_role = False
# - Permission mappings created
# - Role visible in GET /api/v1/roles/
```

### Test 3: Invite User with Custom Role
```bash
# As workspace_admin
POST /api/v1/users/invite
{
  "email": "john@example.com",
  "role": "workspace_user",
  "custom_role_id": "ws-role-5-custom"
}

# Expected:
# - User created with workspace_role_id pointing to custom role
# - User has custom role permissions (not standard workspace_user)
```

### Test 4: Delete Custom Role (With Active Users)
```bash
# As workspace_admin
DELETE /api/v1/roles/{custom_role_id}

# Expected:
# - If users are assigned: 400 error "Cannot delete role: users still assigned"
# - If no users: 200 success, role deleted
```

---

## Summary

**When adding users to an organization:**

1. **System Role Assignment**
   - Frontend sends: `role = "workspace_user"`, `custom_role_id = null`
   - Backend looks up: System workspace_role for this workspace + master_role
   - User gets: Standard permissions for that role level

2. **Custom Role Assignment**
   - Frontend sends: `custom_role_id = "ws-role-5-custom"`
   - Backend looks up: Custom workspace_role by ID
   - User gets: Custom permissions defined in that role

3. **Permission Resolution**
   - System queries: `role_permission_menu_mapping` → `workspace_role_id`
   - Returns: Menu items and permissions for that workspace_role
   - Workspace-isolated: Only workspace_roles from user's workspace

**Key Insight:**
- Both system and custom roles use the same `workspace_roles` table
- Both follow the same permission resolution mechanism
- The only difference is `is_system_role` flag and presence of `custom_role_name`
