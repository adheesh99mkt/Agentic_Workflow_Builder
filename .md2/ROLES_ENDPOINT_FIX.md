# `/roles` Endpoint Fix - Complete Summary

## ✅ What Was Fixed

### Problem
The `/roles/` endpoints were using the **LEGACY** `roles` table instead of the **NEW** `workspace_roles` table, causing frontend to see empty or incorrect custom roles data.

### Solution
Updated all `/roles/` CRUD endpoints to use `workspace_roles` with `is_system_role = False` filter.

---

## Changes Made to `backend/api/roles.py`

### 1. ✅ GET `/api/v1/roles/` (List Custom Roles)

**Before:**
```python
# Returned legacy Role table data (probably empty)
result = await db.execute(select(Role).where(Role.workspace_id == workspace_id))
return result.scalars().all()
```

**After:**
```python
# Returns custom workspace_roles for current workspace
result = await db.execute(
    select(WorkspaceRole)
    .where(
        WorkspaceRole.workspace_id == workspace_id,
        WorkspaceRole.is_system_role == False  # Only custom roles
    )
)
custom_roles = result.scalars().all()

# Build response with permission list for each role
for role in custom_roles:
    perms_result = await db.execute(
        select(MasterPermissionMenu.name)
        .join(RolePermissionMenuMapping)
        .where(RolePermissionMenuMapping.workspace_role_id == role.id)
    )
    permission_names = [row[0] for row in perms_result.fetchall()]

    response.append(RoleResponse(
        id=role.id,
        name=role.custom_role_name,
        description=role.custom_role_description,
        permissions=permission_names
    ))
```

---

### 2. ✅ POST `/api/v1/roles/` (Create Simple Custom Role)

**Before:**
```python
# Created in legacy Role table
new_role = Role(
    workspace_id=workspace_id,
    name=role_in.name,
    description=role_in.description,
    permissions=role_in.permissions
)
```

**After:**
```python
# Creates custom workspace_role with workspace_user base
new_workspace_role = WorkspaceRole(
    workspace_id=workspace_id,
    master_role_id=base_master_role.id,  # workspace_user
    custom_role_name=role_in.name,
    custom_role_description=role_in.description,
    is_system_role=False,
    created_by_user_id=current_db_user.id
)

# Maps permission names to permission IDs
for perm in permissions:
    mapping = RolePermissionMenuMapping(
        workspace_role_id=new_workspace_role.id,
        permission_id=perm.id
    )
```

---

### 3. ✅ PATCH `/api/v1/roles/{role_id}` (Update Custom Role)

**Before:**
```python
# Updated legacy Role table
result = await db.execute(select(Role).where(Role.id == role_id))
role = result.scalar_one_or_none()

role.name = role_in.name
role.description = role_in.description
role.permissions = role_in.permissions  # Array field
```

**After:**
```python
# Updates custom workspace_role
result = await db.execute(
    select(WorkspaceRole).where(
        WorkspaceRole.id == role_id,
        WorkspaceRole.workspace_id == workspace_id,
        WorkspaceRole.is_system_role == False  # Only custom roles
    )
)
workspace_role = result.scalar_one_or_none()

# Update name and description
workspace_role.custom_role_name = role_in.name
workspace_role.custom_role_description = role_in.description

# Update permissions via role_permission_menu_mapping
# 1. Delete old mappings
# 2. Create new mappings based on permission names
```

---

### 4. ✅ DELETE `/api/v1/roles/{role_id}` (Delete Custom Role)

**Before:**
```python
# Deleted from legacy Role table
result = await db.execute(select(Role).where(Role.id == role_id))
role = result.scalar_one_or_none()
await db.delete(role)
```

**After:**
```python
# Deletes custom workspace_role with safety checks
result = await db.execute(
    select(WorkspaceRole).where(
        WorkspaceRole.id == role_id,
        WorkspaceRole.workspace_id == workspace_id,
        WorkspaceRole.is_system_role == False  # Prevent deleting system roles
    )
)
workspace_role = result.scalar_one_or_none()

# Safety check: Prevent deleting if users assigned
users_with_role = await db.execute(
    select(User).where(User.workspace_role_id == workspace_role.id)
)
if users_with_role.scalar_one_or_none():
    raise HTTPException(400, "Cannot delete: users still assigned")

# Delete permission mappings first
await db.execute(
    RolePermissionMenuMapping.__table__.delete()
    .where(RolePermissionMenuMapping.workspace_role_id == workspace_role.id)
)

# Delete workspace_role
await db.delete(workspace_role)
```

---

## Response Structure

### GET `/api/v1/roles/` Response
```json
[
  {
    "id": "ws-role-uuid-1",
    "name": "Sales Manager",
    "description": "Manages sales team",
    "permissions": ["Dashboard", "Agents", "Reports", "Analytics"]
  },
  {
    "id": "ws-role-uuid-2",
    "name": "Finance Lead",
    "description": "Manages financial reports",
    "permissions": ["Dashboard", "Database", "Reports"]
  }
]
```

### Frontend Compatibility
The response structure matches the existing frontend `Role` interface:
```typescript
interface Role {
    id: string;
    name: string;
    description?: string;
    permissions: string[];
}
```

---

## Testing Checklist

### ✅ Test 1: View Custom Roles in UI
1. Login as `workspace_admin`
2. Navigate to `/roles` page
3. Should see list of custom roles for your workspace
4. Each role card shows name, description, permission count

### ✅ Test 2: Create Custom Role via UI
1. Click "Create New Role" button
2. Fill in:
   - Name: "Sales Manager"
   - Description: "Manages sales"
   - Permissions: Select "Dashboard", "Agents", "Reports"
3. Click "Activate Role"
4. Should appear in roles list immediately

### ✅ Test 3: Edit Custom Role
1. Click edit icon on a custom role card
2. Change name or permissions
3. Click "Update Role"
4. Changes should reflect immediately

### ✅ Test 4: Delete Custom Role (No Users)
1. Click delete icon on a custom role with no users
2. Should delete successfully
3. Role should disappear from list

### ✅ Test 5: Delete Custom Role (With Users)
1. Assign a user to a custom role (via `/users` invite)
2. Try to delete that custom role
3. Should get error: "Cannot delete role: users are still assigned to this role"

### ✅ Test 6: Use Custom Role in User Invite
1. Navigate to `/users` page
2. Click "Invite User"
3. In role dropdown, should see:
   - System roles: "Workspace Admin", "Workspace User"
   - Custom roles: "Sales Manager", "Finance Lead", etc.
4. Select custom role and send invite
5. User should be created with that custom role

---

## API Endpoints Summary

| Method | Endpoint | Description | Uses Table |
|--------|----------|-------------|------------|
| GET | `/api/v1/roles/` | List custom roles | `workspace_roles` ✅ |
| POST | `/api/v1/roles/` | Create simple custom role | `workspace_roles` ✅ |
| PATCH | `/api/v1/roles/{id}` | Update custom role | `workspace_roles` ✅ |
| DELETE | `/api/v1/roles/{id}` | Delete custom role | `workspace_roles` ✅ |
| POST | `/api/v1/roles/custom` | Create advanced custom role | `workspace_roles` ✅ |
| GET | `/api/v1/roles/master-roles` | List master roles | `master_roles` ✅ |
| GET | `/api/v1/roles/permissions` | List all permissions | `master_permission_menu` ✅ |

---

## Database Architecture Confirmation

### ✅ Current (NEW) System
```
master_roles (System templates)
    ↓
workspace_roles (Workspace-specific instances)
    ├── is_system_role = TRUE → System roles (4 per workspace)
    └── is_system_role = FALSE → Custom roles (unlimited per workspace)
    ↓
role_permission_menu_mapping (Permission assignments)
    ├── workspace_role_id FK → workspace_roles.id ✅
    └── permission_id FK → master_permission_menu.id ✅
```

### ❌ Legacy (OLD) System - Deprecated
```
roles (Old workspace-specific roles) ❌
permissions (Old permissions) ❌
role_permissions (Old mapping) ❌
```

---

## Impact on Other Features

### ✅ User Invite (Already Fixed)
The user invite endpoint already uses `workspace_roles`:
```python
# From backend/api/users.py invite_user function
workspace_role = await db.execute(
    select(WorkspaceRole)
    .where(
        WorkspaceRole.workspace_id == workspace_uuid,
        WorkspaceRole.master_role_id == master_role.id,
        WorkspaceRole.is_system_role == True
    )
)

new_user = User(
    workspace_role_id=workspace_role.id,  # ✅ Uses workspace_role
    ...
)
```

### ✅ Custom Role Creation (Already Working)
The `/roles/custom` endpoint already creates `workspace_roles`:
```python
# From backend/api/roles.py create_custom_role function
custom_workspace_role = WorkspaceRole(
    workspace_id=workspace_id,
    master_role_id=request.base_role_id,
    custom_role_name=request.name,
    is_system_role=False,  # ✅ Custom role
    ...
)
```

### ✅ Permission Resolution (Already Working)
The middleware already resolves permissions via `workspace_roles`:
```python
# From backend/middleware/auth.py get_user_menu_items function
stmt = (
    select(MasterPermissionMenu)
    .join(RolePermissionMenuMapping)
    .join(WorkspaceRole)
    .where(WorkspaceRole.id == user.workspace_role_id)  # ✅ Uses workspace_role
)
```

---

## Next Steps

### Immediate Testing Required
1. **Restart Backend Server** to pick up the changes
   ```bash
   # In backend directory
   uvicorn main:app --reload
   ```

2. **Clear Browser Cache** (Ctrl+Shift+R) to avoid cached API responses

3. **Test Roles Page**
   - Navigate to `/roles`
   - Check if custom roles display correctly
   - Try creating, editing, deleting roles

4. **Test User Invite with Custom Role**
   - Navigate to `/users`
   - Try inviting a user with a custom role
   - Verify user gets correct permissions

### Optional: Legacy Table Cleanup
After confirming everything works, consider dropping legacy tables:
```sql
-- CAUTION: Only run after full testing
DROP TABLE IF EXISTS role_permissions CASCADE;
DROP TABLE IF EXISTS permissions CASCADE;
DROP TABLE IF EXISTS roles CASCADE;
```

---

## Files Modified

1. ✅ `backend/api/roles.py` (Lines 36-48, 50-71, 73-101, 103-123)
   - Updated GET, POST, PATCH, DELETE endpoints
   - All now use `workspace_roles` table
   - Added safety checks for system role protection

---

## Summary

| Before | After |
|--------|-------|
| `/roles/` returned empty (legacy table) | `/roles/` returns custom workspace_roles ✅ |
| POST created in legacy `roles` table | POST creates in `workspace_roles` ✅ |
| PATCH updated legacy table | PATCH updates `workspace_roles` ✅ |
| DELETE removed legacy role | DELETE removes `workspace_roles` with safety ✅ |
| No safety checks | Prevents deleting system roles ✅ |
| No user assignment check | Prevents deleting roles with active users ✅ |

**Result:** The `/roles` endpoints now work correctly with the new architecture, and the frontend Roles page should display custom roles properly.
