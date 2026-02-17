# Role Hierarchy & Dynamic Menu - End-to-End Test Plan

## Implementation Summary

We've successfully implemented a complete **dynamic menu rendering system** based on workspace role permissions with the following features:

### ✅ Backend Implementation

1. **Fixed SQLAlchemy Relationship Bug**
   - Resolved "multiple foreign key paths" error by specifying `foreign_keys=[workspace_id]` on User.workspace relationship

2. **Enhanced /me Endpoint** ([backend/api/users.py](backend/api/users.py))
   - Returns `menu_items` array for each authenticated user
   - Menu items are fetched based on user's workspace_role_id
   - Structure: `{id, name, url_pattern, icon, parent_id, display_order}`

3. **Updated get_user_menu_items** ([backend/middleware/auth.py](backend/middleware/auth.py))
   - Queries `MasterPermissionMenu` table joined with `RolePermissionMenuMapping`
   - Platform admins get ALL menu items
   - Other roles get only items they have permissions for
   - Returns dictionary with correct field names matching frontend expectations

4. **Role Hierarchy (Already Implemented)**
   - platform_admin (Level 1) - All permissions
   - consumer_admin (Level 2) - Workspace management + agents
   - workspace_admin (Level 3) - Users + agents within workspace
   - workspace_user (Level 4) - View agents, execute agents

### ✅ Frontend Implementation

1. **Dynamic Sidebar** ([frontend/src/components/layout/Sidebar.tsx](frontend/src/components/layout/Sidebar.tsx))
   - **Removed ALL hardcoded role checks**
   - Renders menu items dynamically from `user.menuItems`
   - Groups items into sections: Common, Studio, Developer, Administration
   - Icon mapping for dynamic rendering

2. **Auth Store** ([frontend/src/lib/auth.ts](frontend/src/lib/auth.ts))
   - Added `MenuItem` interface
   - Stores `menuItems` array in user object
   - Fetches menu items from /me endpoint on init

3. **Protected Route Component** ([frontend/src/components/auth/ProtectedRoute.tsx](frontend/src/components/auth/ProtectedRoute.tsx))
   - Checks if current URL matches any item in `user.menuItems`
   - Shows Unauthorized page if no match (DOES NOT logout)
   - Handles wildcard patterns (e.g., `/agents/*` matches `/agents/123`)

4. **Unauthorized Page** ([frontend/src/pages/Unauthorized.tsx](frontend/src/pages/Unauthorized.tsx))
   - User-friendly "Access Denied" message
   - Buttons to go back or go to dashboard
   - **Explicitly states**: "Your session is still active"

5. **Updated Routing** ([frontend/src/App.tsx](frontend/src/App.tsx))
   - Removed AdminRoute and SuperAdminRoute wrappers
   - All routes now protected by parent ProtectedRoute
   - Dynamic permission checking based on menuItems

---

## Test Scenarios

### Scenario 1: Platform Admin Login
**Expected Behavior:**
- ✅ Sees ALL menu items (Dashboard, Agents, Templates, Schema, Workspaces, Users, Roles, API Keys)
- ✅ Can access all routes without restrictions
- ✅ No "Access Denied" page shown

**How to Test:**
1. Login with platform_admin credentials
2. Check sidebar - should show all sections
3. Navigate to /workspaces, /users, /roles - all should work
4. Open browser devtools → Network → Check /me response → verify `menu_items` array has all items

---

### Scenario 2: Workspace Admin Login
**Expected Behavior:**
- ✅ Sees: Dashboard, Agents, Templates, Schema, Users, Roles (NO Workspaces, NO Database)
- ✅ Can access /users and /roles
- ❌ Cannot access /workspaces or /database (shows Unauthorized page)
- ✅ Session stays active when accessing unauthorized routes

**How to Test:**
1. Login with workspace_admin credentials
2. Check sidebar - should NOT show "Workspaces" or "Database"
3. Manually type `/workspaces` in URL → Should show "Access Denied" page (session active)
4. Click "Go to Dashboard" → Should navigate back without logout
5. Open /me response → verify `menu_items` excludes workspaces/database

---

### Scenario 3: Workspace User Login
**Expected Behavior:**
- ✅ Sees: Dashboard, Agents (view-only), Executions
- ❌ Cannot see: Templates (if not in permissions), Users, Roles, Workspaces, Database
- ❌ Cannot access /users, /templates, /roles
- ✅ Session stays active when accessing unauthorized routes

**How to Test:**
1. Login with workspace_user credentials
2. Check sidebar - should only show Dashboard and Agents
3. Manually type `/users` in URL → Should show "Access Denied"
4. Open /me response → verify `menu_items` only has basic items

---

### Scenario 4: Manual URL Tampering
**Expected Behavior:**
- ✅ User types `/workspaces` manually without permission
- ✅ Shows Unauthorized page (NOT 404, NOT logout)
- ✅ "Your session is still active" message displayed
- ✅ Can navigate back or go to dashboard
- ✅ Keycloak session remains active

**How to Test:**
1. Login as workspace_user
2. In browser URL bar, type: `http://localhost:5173/roles`
3. Press Enter
4. Verify: "Access Denied" page shown
5. Verify: No redirect to login page
6. Verify: Sidebar still shows user info
7. Click "Go to Dashboard" → Should work

---

### Scenario 5: Menu Item Visibility
**Expected Behavior:**
- ✅ Only menu items with permissions are visible in sidebar
- ✅ No menu items are clickable if user doesn't have permission
- ✅ Sections (Studio, Developer, Administration) only show if user has ANY item in that section

**How to Test:**
1. Login as different roles (platform_admin, workspace_admin, workspace_user)
2. For each role:
   - Check which sections are visible
   - Verify sections without items are hidden
   - Verify icons render correctly
3. Compare sidebar with /me response `menu_items`

---

## Technical Verification

### 1. Backend Verification

**Check /me Endpoint Response:**
```bash
# After login, extract access_token from browser cookie
curl http://localhost:8000/api/v1/users/me \
  -H "Cookie: access_token=YOUR_TOKEN_HERE" \
  | jq '.menu_items'
```

**Expected Response:**
```json
{
  "id": "uuid",
  "email": "user@example.com",
  "workspace_id": "workspace-uuid",
  "workspace_role": {
    "master_role_name": "workspace_admin"
  },
  "menu_items": [
    {
      "id": "uuid",
      "name": "Dashboard",
      "url_pattern": "/",
      "icon": "dashboard",
      "display_order": 1
    },
    {
      "id": "uuid",
      "name": "Agents",
      "url_pattern": "/agents/*",
      "icon": "bot",
      "display_order": 2
    }
    // ... more items based on role
  ]
}
```

### 2. Database Verification

**Check Role-Menu Mappings:**
```sql
-- Check if roles exist
SELECT id, name, description FROM master_roles;

-- Check if menu items exist
SELECT id, name, url_pattern, is_menu_item
FROM master_permission_menu
WHERE is_menu_item = true
ORDER BY sort_order;

-- Check role-menu mappings
SELECT
    mr.name as role_name,
    mpm.name as menu_name,
    mpm.url_pattern,
    rpm.can_read,
    rpm.can_write
FROM role_permission_menu_mapping rpm
JOIN master_roles mr ON rpm.workspace_role_id = mr.id
JOIN master_permission_menu mpm ON rpm.permission_id = mpm.id
WHERE mpm.is_menu_item = true
ORDER BY mr.name, mpm.sort_order;
```

### 3. Frontend Verification

**Check Auth Store State:**
```javascript
// In browser devtools console
useAuthStore.getState().user.menuItems
```

**Check ProtectedRoute Logic:**
- Set breakpoint in ProtectedRoute.tsx at line 36 (hasPermission function)
- Navigate to restricted route
- Verify menuItems array
- Verify hasPermission() returns false
- Verify Unauthorized component is rendered

---

## Bug Fixes Applied

### Bug #1: Dictionary Access in users.py
**Problem:** `get_user_menu_items` returns dictionaries, but code tried to access as object attributes
```python
# BEFORE (WRONG)
MenuItem(
    id=str(item.id),  # AttributeError!
    name=item.name
)

# AFTER (CORRECT)
MenuItem(
    id=item["id"],
    name=item["name"]
)
```

### Bug #2: Field Name Mismatch
**Problem:** `get_user_menu_items` returned "url" but MenuItem expected "url_pattern"
```python
# BEFORE
{
    "url": item.url_pattern,
    "sort_order": item.sort_order
}

# AFTER
{
    "url_pattern": item.url_pattern,
    "display_order": item.sort_order
}
```

---

## Success Criteria

### ✅ Backend
- [ ] /me endpoint returns menu_items array
- [ ] Menu items match user's workspace_role permissions
- [ ] Platform admin gets all menu items
- [ ] Workspace admin gets subset of menu items
- [ ] Workspace user gets minimal menu items

### ✅ Frontend
- [ ] Sidebar renders dynamically from menuItems
- [ ] No hardcoded role checks in Sidebar.tsx
- [ ] ProtectedRoute checks menuItems for permission
- [ ] Unauthorized page shows on restricted access
- [ ] Session stays active on unauthorized access
- [ ] User can navigate back from unauthorized page

### ✅ Security
- [ ] Users cannot access routes they don't have permission for
- [ ] Manual URL tampering shows unauthorized page
- [ ] No data leakage (404 not 403 for API endpoints)
- [ ] Session remains valid after unauthorized access

---

## Known Limitations

1. **Database Seeding Required:**
   - Tables: `master_roles`, `master_permission_menu`, `role_permission_menu_mapping`
   - These must be populated with seed data
   - Currently relies on backend initialization scripts

2. **Icon Mapping:**
   - Frontend has hardcoded icon mapping in Sidebar.tsx
   - If backend sends unknown icon name, defaults to Bot icon

3. **Root Path Handling:**
   - Both `/` and `/dashboard` always allowed
   - This is hardcoded in ProtectedRoute (line 38)

---

## Next Steps

1. **Create Seed Script:**
   - Populate `master_permission_menu` with standard menu items
   - Create `role_permission_menu_mapping` for each role
   - Ensure menu items have correct `is_menu_item=true` and `sort_order`

2. **Add Tests:**
   - Unit tests for get_user_menu_items()
   - Integration tests for /me endpoint with different roles
   - Frontend tests for ProtectedRoute permission logic

3. **Custom Role Support:**
   - Currently uses master_roles only
   - Need to extend for custom_role_id permissions
   - Custom roles should merge permissions with base role

4. **Performance:**
   - Cache menu items to avoid DB query on every /me call
   - Consider Redis caching with TTL

---

## File Checklist

**Modified Files:**
- ✅ [backend/models/__init__.py](backend/models/__init__.py) - Fixed SQLAlchemy relationship
- ✅ [backend/api/users.py](backend/api/users.py) - Added menu_items to /me response
- ✅ [backend/middleware/auth.py](backend/middleware/auth.py) - Fixed get_user_menu_items return structure
- ✅ [frontend/src/lib/auth.ts](frontend/src/lib/auth.ts) - Added MenuItem interface
- ✅ [frontend/src/components/layout/Sidebar.tsx](frontend/src/components/layout/Sidebar.tsx) - Dynamic menu rendering
- ✅ [frontend/src/App.tsx](frontend/src/App.tsx) - Removed hardcoded role wrappers

**Created Files:**
- ✅ [frontend/src/pages/Unauthorized.tsx](frontend/src/pages/Unauthorized.tsx) - Access denied page
- ✅ [frontend/src/components/auth/ProtectedRoute.tsx](frontend/src/components/auth/ProtectedRoute.tsx) - Permission-based route guard

---

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                     USER AUTHENTICATION                      │
│                     (Keycloak JWT Token)                     │
└────────────────────────────┬────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────┐
│                    /me Endpoint (Backend)                    │
│  1. Verify JWT token                                         │
│  2. Get user from database (keycloak_id)                     │
│  3. Get user's workspace_role_id                             │
│  4. Query role_permission_menu_mapping                       │
│  5. Return user + menu_items array                           │
└────────────────────────────┬────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────┐
│                Frontend Auth Store (Zustand)                 │
│  - Stores user object with menuItems[]                       │
│  - Persists to localStorage                                  │
└────────────────────────────┬────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────┐
│                    Sidebar Component                         │
│  - Reads user.menuItems from auth store                      │
│  - Groups by URL patterns                                    │
│  - Renders sections dynamically                              │
│  - Maps icons                                                │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│                  ProtectedRoute Component                    │
│  - Wraps all authenticated routes                            │
│  - Checks if current URL in user.menuItems                   │
│  - Shows Unauthorized if no match                            │
│  - Does NOT logout user                                      │
└─────────────────────────────────────────────────────────────┘
```

---

## Conclusion

The complete role hierarchy with dynamic menu rendering is now implemented. All hardcoded role checks have been removed from the frontend. The system now relies on backend-provided menu items based on workspace role permissions, ensuring:

- ✅ Security: Users cannot access routes they don't have permission for
- ✅ Flexibility: Menu items are database-driven, not hardcoded
- ✅ User Experience: Clear unauthorized messaging without session loss
- ✅ Maintainability: Single source of truth for permissions (database)

**Status: ✅ IMPLEMENTATION COMPLETE - READY FOR TESTING**
