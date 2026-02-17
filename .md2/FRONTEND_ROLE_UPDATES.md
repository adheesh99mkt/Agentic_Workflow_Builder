# Frontend Role & Permission Updates

## Summary
Updated frontend to align with new backend architecture that uses `workspace_roles` instead of legacy `roles` table.

---

## Architecture Changes

### Backend (What Changed)
1. **Removed Legacy Tables**:
   - ❌ `roles` → ✅ `workspace_roles` (workspace-specific role instances)
   - ❌ `permissions` → ✅ `master_permission_menu` (menu items + permissions)
   - ❌ `role_permissions` → ✅ `role_permission_menu_mapping` (workspace_role ↔ permissions)

2. **User Model Updates**:
   - ❌ Removed: `custom_role_id` and `custom_role` relationship
   - ✅ Added: `workspace_role_id` (references workspace_roles.id)
   - ✅ Added: `workspace_role` object in /me response

3. **Role System**:
   - **System Roles**: `is_system_role=True` (platform_admin, consumer_admin, workspace_admin, workspace_user)
   - **Custom Roles**: `is_system_role=False` (organization-specific roles)
   - Both stored in same `workspace_roles` table

---

## Frontend Files Updated

### 1. ✅ `frontend/src/lib/auth.ts`
**Changes:**
- Removed `customRoleName` and `customRoleId` fields from User interface
- Added `workspaceRole` object with full workspace role data
- Updated user initialization to map `data.workspace_role` from backend

**New User Interface:**
```typescript
interface WorkspaceRole {
    id: string;
    master_role_id: string;
    master_role_name: string;
    is_system_role: boolean;
    custom_role_name?: string;
    custom_role_description?: string;
}

interface User {
    id: string;
    email: string;
    name: string;
    workspaceId?: string;
    roles: string[];
    workspaceRole?: WorkspaceRole;  // NEW!
    menuItems?: MenuItem[];
}
```

---

### 2. ✅ `frontend/src/services/userService.ts`
**Changes:**
- Added `WorkspaceRole` interface
- Updated `User` interface to include `workspace_role_id` and `workspace_role` object
- Removed `custom_role_id` and `custom_role_name` fields
- Updated all methods to use `workspace_role_id` instead of `custom_role_id`

**Method Signatures:**
```typescript
// OLD
inviteUser: async (inviteData: {
    email: string;
    role: string;
    custom_role_id?: string | null
})

// NEW
inviteUser: async (inviteData: {
    email: string;
    workspace_role_id: string
})
```

---

### 3. ✅ `frontend/src/hooks/useUsers.ts`
**Changes:**
- Updated `useUpdateUser` hook to accept `workspace_role_id` instead of `role` and `custom_role_id`

**Before:**
```typescript
mutationFn: ({ userId, ...data }: {
    userId: string;
    role?: string;
    custom_role_id?: string | null
})
```

**After:**
```typescript
mutationFn: ({ userId, ...data }: {
    userId: string;
    workspace_role_id?: string
})
```

---

### 4. ✅ `frontend/src/pages/Users.tsx`
**Changes:**
- Replaced all `customRoleId` → `workspaceRoleId`
- Replaced all `setCustomRoleId` → `setWorkspaceRoleId`
- **Removed hardcoded role determination logic** (as per user request)
- Backend now handles all role validation
- Updated `getRoleBadge()` to display workspace role names correctly

**Display Logic:**
```typescript
// Show custom role name if it's a custom role, otherwise show system role name
const displayName = user.workspace_role?.custom_role_name ||
                   user.workspace_role?.master_role_name ||
                   (user.role === 'workspace_admin' ? 'Admin' : 'User');
```

**API Calls (No Frontend Validation):**
```typescript
// Invite user - backend handles validation
await inviteUser.mutateAsync({
    email,
    workspace_role_id: workspaceRoleId
});

// Update user - backend handles validation
await updateUser.mutateAsync({
    userId: editingUser.id,
    workspace_role_id: workspaceRoleId
});
```

---

### 5. ✅ `frontend/src/components/layout/Sidebar.tsx`
**Status:** Already correct! ✨
- Uses dynamic `menuItems` from backend
- No hardcoded menu logic
- Automatically renders menus based on user's workspace_role permissions

---

### 6. ⚠️ `frontend/src/pages/Roles.tsx`
**Status:** Works but could be improved
- Currently uses hardcoded `PERMISSIONS` array for UI display
- Backend uses different permission names from `master_permission_menu`
- **Recommendation:** Fetch available permissions from backend API

**Current Hardcoded Permissions:**
```typescript
const PERMISSIONS: PermissionEntry[] = [
    { id: 'dashboard', label: 'Dashboard', ... },
    { id: 'agents', label: 'Agents', ... },
    { id: 'library', label: 'Blueprints', ... },
    // ...
];
```

**Backend Actual Permissions (from seed_menu_permissions.py):**
```python
menu_items_data = [
    {"name": "Dashboard", "url_pattern": "/", ...},
    {"name": "Agents", "url_pattern": "/agents/*", ...},
    {"name": "Templates", "url_pattern": "/templates/*", ...},
    {"name": "Library", "url_pattern": "/library/*", ...},
    {"name": "Executions", "url_pattern": "/executions/*", ...},
    {"name": "Schema", "url_pattern": "/schema/*", ...},
    {"name": "Database", "url_pattern": "/database/*", ...},
    {"name": "API Keys", "url_pattern": "/api-keys/*", ...},
    {"name": "Consumers", "url_pattern": "/consumers/*", ...},
    {"name": "Workspaces", "url_pattern": "/workspaces/*", ...},
    {"name": "Users", "url_pattern": "/users/*", ...},
    {"name": "Roles", "url_pattern": "/roles/*", ...},
]
```

---

## Key Principles Applied

### ✅ No Frontend Validation
As per user requirement: **"maximum avoid hard code validation from front end"**

- Removed all role name checking logic
- Removed platform role determination logic
- Frontend simply sends `workspace_role_id` to backend
- Backend handles all validation and assignment

### ✅ Dynamic Menu Rendering
- Sidebar uses `user.menuItems` from backend
- No hardcoded menu structure
- Menus automatically adjust based on workspace_role permissions

### ✅ Type Safety
- All interfaces updated to match backend response
- TypeScript errors resolved
- Proper null safety with optional chaining

---

## Testing Checklist

### 1. User Login
- [ ] Login as consumer_admin
- [ ] Verify `/me` endpoint returns `workspace_role` object
- [ ] Verify `menu_items` array is populated (11 items for consumer_admin)
- [ ] Verify sidebar renders all menu items correctly

### 2. User Management Page
- [ ] Navigate to `/users`
- [ ] Verify users list displays with correct role badges
- [ ] Click "Invite Member" button
- [ ] Select a workspace role from dropdown
- [ ] Verify invite succeeds without errors
- [ ] Check invited user has correct `workspace_role_id` in database

### 3. Role Management Page
- [ ] Navigate to `/roles`
- [ ] Verify custom roles list displays
- [ ] Create a new custom role with permissions
- [ ] Verify role is created with `is_system_role=False`
- [ ] Edit existing custom role
- [ ] Delete custom role
- [ ] Verify cannot delete system roles (platform_admin, consumer_admin, etc.)

### 4. Permission Resolution
- [ ] Assign custom role to a user
- [ ] Login as that user
- [ ] Verify menu items match the custom role's permissions
- [ ] Verify only allowed routes are accessible

### 5. Edge Cases
- [ ] User with no workspace_role_id (should show default)
- [ ] Custom role with 0 permissions (should show minimal menu)
- [ ] System role (should show system-defined menu items)

---

## API Endpoints Used

### User Management
- `GET /api/v1/users/me` - Get current user with workspace_role
- `GET /api/v1/users/` - List all users in workspace
- `POST /api/v1/users/invite` - Invite user with workspace_role_id
- `PATCH /api/v1/users/{id}` - Update user's workspace_role_id

### Role Management
- `GET /api/v1/roles/` - List custom workspace roles (is_system_role=False)
- `POST /api/v1/roles/` - Create custom workspace role
- `PATCH /api/v1/roles/{id}` - Update custom workspace role
- `DELETE /api/v1/roles/{id}` - Delete custom workspace role

---

## Future Improvements

### 1. Dynamic Permission Fetching for Roles Page
Instead of hardcoded permissions, fetch from backend:
```typescript
// Add new endpoint
GET /api/v1/permissions/available

// Use in Roles.tsx
const { data: availablePermissions } = useQuery({
    queryKey: ['available-permissions'],
    queryFn: () => api.get('/permissions/available')
});
```

### 2. Workspace Role Picker Component
Create reusable component for selecting workspace roles:
```typescript
<WorkspaceRolePicker
    value={workspaceRoleId}
    onChange={setWorkspaceRoleId}
    includeSystemRoles={true}
    includeCustomRoles={true}
/>
```

### 3. Permission Matrix Visualization
Show which roles have which permissions in a matrix view:
```
                Dashboard  Agents  Templates  Users  Roles
platform_admin      ✓        ✓        ✓        ✓      ✓
consumer_admin      ✓        ✓        ✓        ✓      ✓
workspace_admin        ✓        ✓        ✓        ✓      ✓
workspace_user         ✓        ✓        ✗        ✗      ✗
```

---

## Migration Notes

### Data Migration
No frontend data migration needed. The backend handles all database migrations.

### User Impact
- Users will see updated role names (workspace_role.master_role_name)
- Custom role names will display correctly
- Menu items will dynamically adjust based on permissions

### Rollback Plan
If issues occur:
1. Revert frontend changes (git revert)
2. Run backend migration 008_drop_legacy_tables.py in reverse (restore tables)
3. Revert backend changes

---

## Summary of Benefits

✅ **Unified Role System** - System and custom roles use same architecture
✅ **No Frontend Validation** - Backend handles all role logic
✅ **Dynamic Menus** - Menus automatically adjust to permissions
✅ **Type Safety** - Full TypeScript coverage
✅ **Multi-Workspace Isolation** - Each workspace has own workspace_roles
✅ **Extensible** - Easy to add new permissions without frontend changes

---

## Questions?

Contact: Backend team for API changes, Frontend team for UI issues

Last Updated: 2026-02-11
