# Role Hierarchy Redesign - Architecture Document

## Executive Summary

Complete restructuring of the role-based access control (RBAC) system to support a 4-tier hierarchy with granular, URL-based permissions.

## Current State vs Desired State

### Current Roles
```
platform_admin (realm role)
├── workspace_admin (client role)
├── workspace_user (client role)
├── workspace_analyst (client role)
└── workspace_viewer (client role)
```

### New Hierarchy
```
platform_admin (realm role - Agent Builder Owners)
└── consumer_admin (client role - App Integrators like ICAP)
    └── workspace_admin (client role - Businesses/Organizations)
        └── workspace_user (client role - Employees)
```

## Role Definitions

### 1. Platform Admin (Realm Role)
- **Who**: Agent Builder owners (your company)
- **Keycloak**: Realm-level role in `ai_platform` realm
- **Access**: Full system access
- **Can Manage**:
  - Consumers (consumer_admin users)
  - System configuration
  - All monitoring and analytics
- **Cannot Directly Manage**: Individual workspaces/users (goes through consumer_admin)
- **UI Tabs**: All tabs including "Consumers" tab

### 2. Consumer Admin (Client Role - backend_client)
- **Who**: Application owners who integrate Agent Builder (e.g., ICAP)
- **Keycloak**: Client role in `backend_client`
- **Access**: All features except "Consumers" tab
- **Can Manage**:
  - Their workspace admins
  - Their workspace users (through workspace admins)
  - Agent templates and configurations
- **Registration**:
  - Public signup (becomes consumer_admin by default)
  - Direct addition by platform_admin
- **UI Tabs**: Workspaces, Templates, Agents, Schemas, etc. (No "Consumers" tab)

### 3. Workspace Admin (Client Role - backend_client)
- **Who**: Organizations/businesses who bought the consumer's application
- **Keycloak**: Client role in `backend_client`
- **Access**: All features except "Consumers" and standard "Users" tabs
- **Can Manage**:
  - Their workspace users (employees)
  - User permissions within their workspace
  - Agent workflows for their organization
- **Registration**: Invited by consumer_admin
- **UI Tabs**: Custom "Workspaces" view (their users), Agents, Schemas, Templates (No "Consumers" or global "Users")

### 4. Workspace User (Client Role - backend_client)
- **Who**: Employees of the workspace admin's organization
- **Keycloak**: Client role in `backend_client`
- **Access**: Custom permissions assigned by workspace_admin
- **Can Manage**: Based on granted permissions (read/execute agents, view data, etc.)
- **Registration**: Invited by workspace_admin or consumer_admin (with workspace mapping)
- **UI Tabs**: Based on assigned permissions

## Database Schema Changes

### 1. UserRole Enum Update
```sql
-- OLD
CREATE TYPE user_role_enum AS ENUM (
    'platform_admin',
    'workspace_admin',
    'workspace_user',
    'workspace_analyst',
    'workspace_viewer',
    'custom'
);

-- NEW
CREATE TYPE user_role_enum AS ENUM (
    'platform_admin',
    'consumer_admin',  -- renamed from workspace_admin
    'workspace_admin',     -- renamed from workspace_user
    'workspace_user',      -- new
    'custom'            -- kept for future flexibility
);
```

### 2. Permission Table Enhancement
```sql
ALTER TABLE permissions
ADD COLUMN route VARCHAR(255) NOT NULL,  -- URL/route path
ADD COLUMN method VARCHAR(10) DEFAULT 'GET',  -- HTTP method
ADD COLUMN is_menu_item BOOLEAN DEFAULT FALSE;  -- Shows in navigation?

-- Example permissions
INSERT INTO permissions (name, resource, action, route, method, is_menu_item) VALUES
('view_consumers', 'consumers', 'read', '/api/v1/consumers', 'GET', true),
('manage_consumers', 'consumers', 'manage', '/api/v1/consumers/*', 'ALL', true),
('view_workspaces', 'workspaces', 'read', '/api/v1/workspaces', 'GET', true),
('manage_agents', 'agents', 'manage', '/api/v1/agents/*', 'ALL', true);
```

### 3. Role-Permission Mappings Table
```sql
-- This already exists but will be populated
CREATE TABLE role_permissions (
    id UUID PRIMARY KEY,
    role_id UUID REFERENCES roles(id) ON DELETE CASCADE,
    permission_id UUID REFERENCES permissions(id) ON DELETE CASCADE,
    UNIQUE(role_id, permission_id)
);
```

### 4. Users Table Hierarchy
```sql
-- Add parent-child relationship for user hierarchy
ALTER TABLE users
ADD COLUMN created_by_user_id UUID REFERENCES users(id) ON DELETE SET NULL,
ADD COLUMN parent_workspace_id UUID REFERENCES workspaces(id) ON DELETE SET NULL;

-- Track which consumer owns which workspace
ALTER TABLE workspaces
ADD COLUMN consumer_id UUID REFERENCES users(id) ON DELETE SET NULL;  -- Links to consumer_admin user
```

## Permission Matrix

| Permission | platform_admin | consumer_admin | workspace_admin | workspace_user |
|-----------|----------------|----------------|--------------|-------------|
| View Consumers Tab | ✅ | ❌ | ❌ | ❌ |
| Manage Consumers | ✅ | ❌ | ❌ | ❌ |
| View Workspaces (Consumers) | ✅ | ✅ | ❌ | ❌ |
| Manage Workspaces | ✅ | ✅ | ❌ | ❌ |
| View Users (Workspace's Users) | ✅ | ✅ | ✅ | Based on permission |
| Manage Users | ✅ | ✅ | ✅ | ❌ |
| View Agents | ✅ | ✅ | ✅ | Based on permission |
| Create Agents | ✅ | ✅ | ✅ | Based on permission |
| Manage Templates | ✅ | ✅ | ✅ | Based on permission |
| View Schemas | ✅ | ✅ | ✅ | Based on permission |
| Execute Agents | ✅ | ✅ | ✅ | Based on permission |
| View Analytics | ✅ | ✅ | ✅ | Based on permission |

## Registration & Invitation Flows

### Flow 1: Platform Admin → Consumer Admin
```
1. Platform admin navigates to "Consumers" tab
2. Clicks "Add Consumer" button
3. Fills form: email, name (role = consumer_admin is locked)
4. System:
   - Creates Keycloak user with consumer_admin role
   - Creates workspace record (consumer's workspace)
   - Creates user record in DB
   - Sends invitation email
5. Consumer receives email, sets password, logs in
```

### Flow 2: Consumer Admin → Workspace Admin
```
1. Consumer admin navigates to "Workspaces" tab
2. Clicks "Add Workspace" button
3. Fills form: email, name, workspace name (role = workspace_admin is locked)
4. System:
   - Creates Keycloak user with workspace_admin role
   - Creates workspace record (business's workspace) linked to consumer
   - Creates user record in DB
   - Sends invitation email
5. Workspace admin receives email, sets password, logs in
```

### Flow 3: Consumer/Workspace Admin → Workspace User
```
1. Consumer admin OR workspace admin navigates to "Users" section
2. Clicks "Add User" button
3. Sees invitation modal with toggle:
   - Toggle OFF (ADMIN): Creates workspace_admin
   - Toggle ON (USER): Creates workspace_user
     - Shows dropdown: "Select Workspace Admin" (if consumer is inviting)
4. Fills form: email, name, permissions (if workspace_user)
5. System:
   - Creates Keycloak user with appropriate role
   - Creates user record linked to workspace
   - Creates permission mappings (if workspace_user)
   - Sends invitation email
6. User receives email, sets password, logs in
```

### Flow 4: Public Signup (Becomes Consumer)
```
1. User navigates to public signup page
2. Fills form: email, name, company
3. System:
   - Creates Keycloak user with consumer_admin role
   - Creates workspace record for their company
   - Creates user record in DB
   - Sends verification email
4. User verifies email, sets password, logs in as consumer_admin
```

## API Endpoint Changes

### New Endpoints
```
POST   /api/v1/consumers              - Add consumer (platform_admin only)
GET    /api/v1/consumers              - List consumers (platform_admin only)
GET    /api/v1/consumers/{id}         - Get consumer details
PUT    /api/v1/consumers/{id}         - Update consumer
DELETE /api/v1/consumers/{id}         - Remove consumer

POST   /api/v1/workspaces                - Add workspace (consumer_admin only)
GET    /api/v1/workspaces                - List workspaces (scoped by role)
GET    /api/v1/workspaces/{id}/users     - List users under workspace
POST   /api/v1/workspaces/{id}/users     - Add user to workspace

POST   /api/v1/invitations/consumer   - Invite consumer (platform_admin)
POST   /api/v1/invitations/workspace     - Invite workspace admin (consumer_admin)
POST   /api/v1/invitations/user       - Invite workspace user (workspace_admin/consumer_admin)

GET    /api/v1/permissions            - List available permissions
GET    /api/v1/roles/{id}/permissions - Get role's permissions
PUT    /api/v1/users/{id}/permissions - Update user permissions (workspace_admin only)
```

### Updated Endpoints
```
GET    /api/v1/users/me               - Returns role + permissions
POST   /api/v1/auth/signup            - Public signup (creates consumer_admin)
```

## Middleware Implementation

### Permission Checker Decorator
```python
def require_permission(permission_name: str):
    """
    Check if user has specific permission.
    Also checks route-level permissions from permissions table.
    """
    async def permission_checker(
        request: Request,
        current_user: TokenData = Depends(get_current_user),
        db: AsyncSession = Depends(get_db)
    ):
        # platform_admin has all permissions
        if "platform_admin" in current_user.roles:
            return current_user

        # Check if user's role has this permission
        # Query role_permissions table
        has_permission = await check_user_permission(
            db, current_user.user_id, permission_name
        )

        if not has_permission:
            raise HTTPException(
                status_code=404,  # 404 instead of 403 for security
                detail="Permission denied"
            )

        return current_user
    return permission_checker


def require_route_access(route: str, method: str):
    """
    Check if user can access specific route based on permissions table.
    """
    # Implementation checks permissions.route field
    pass
```

### Route Guards
```python
# In main.py or middleware
@app.middleware("http")
async def permission_middleware(request: Request, call_next):
    """
    Global middleware to check route-level permissions.
    Returns 404 for unauthorized routes.
    """
    # Skip auth routes
    if request.url.path.startswith("/api/v1/auth"):
        return await call_next(request)

    # Get current user from token
    # Check if route requires permission
    # Query permissions table for matching route
    # Verify user has permission
    # Return 404 if denied

    return await call_next(request)
```

## Frontend Changes

### Navigation Structure

#### Platform Admin View
```
- Dashboard
- Consumers (NEW)
  - List consumers
  - Add consumer
  - Manage consumer settings
- Templates
- Monitoring
- System Settings
```

#### Consumer Admin View
```
- Dashboard
- Workspaces (was "Current Workspaces")
  - List my workspaces
  - Add workspace
  - Manage workspace settings
- Agents
- Templates
- Schemas
- Analytics
```

#### Workspace Admin View
```
- Dashboard
- Workspaces (renamed from "Users" - shows their employees)
  - List employees
  - Add employee
  - Manage employee permissions
- Agents
- Schemas
- Executions
```

#### Workspace User View
```
- Dashboard (based on permissions)
- Agents (if permitted)
- Executions (if permitted)
- Analytics (if permitted)
```

### Permission-Based Routing
```typescript
// Route guard
const canAccessRoute = (route: string, userPermissions: Permission[]) => {
  const requiredPermission = routePermissionMap[route];
  return userPermissions.some(p => p.route === route);
};

// If user tries to access unauthorized route
if (!canAccessRoute(currentRoute, user.permissions)) {
  return <NotFoundPage />; // Show 404, not 403
}
```

## Keycloak Configuration Steps

### Step 1: Update Realm Roles
```
Realm: ai_platform
- Keep: platform_admin (realm role)
```

### Step 2: Update Client Roles (backend_client)
```
Client: backend_client
- Remove: workspace_admin, workspace_user, workspace_analyst, workspace_viewer
- Add: consumer_admin, workspace_admin (new), workspace_user (new)
```

### Step 3: Default Role Mappers
```
- New user signup → auto-assign consumer_admin role
- Invitation with workspace_admin → assign workspace_admin role
- Invitation with workspace_user → assign workspace_user role
```

### Step 4: Role Hierarchy (Composite Roles)
```
platform_admin (includes all permissions)
└── consumer_admin (includes workspace_admin permissions)
    └── workspace_admin (includes basic user permissions)
        └── workspace_user (minimal permissions)
```

## Migration Strategy

### Phase 1: Database Schema (Safe)
1. Add new enum values to user_role_enum
2. Add route column to permissions table
3. Add hierarchy columns to users/workspaces tables
4. Keep old roles temporarily

### Phase 2: Data Migration (Careful)
1. Map existing users:
   - workspace_admin → consumer_admin (if they manage multiple workspaces)
   - workspace_admin → workspace_admin (if they manage single workspace)
   - workspace_user → workspace_user
   - workspace_analyst → workspace_user (with analyst permissions)
   - workspace_viewer → workspace_user (with viewer permissions)
2. Seed permissions table with routes
3. Create role-permission mappings

### Phase 3: Code Update (Coordinated)
1. Update middleware/auth.py with new roles
2. Update API endpoints
3. Add permission checking
4. Update frontend routing

### Phase 4: Keycloak Update (Critical)
1. Create new roles in Keycloak
2. Migrate existing users to new roles
3. Remove old roles
4. Test thoroughly

### Phase 5: Cleanup (Final)
1. Remove old enum values
2. Remove old role checks from code
3. Update documentation

## Security Considerations

1. **404 Instead of 403**: Unauthorized users get 404 to avoid information disclosure
2. **Token Validation**: Always verify both Keycloak role AND database permissions
3. **Workspace Isolation**: Enforce workspace_id in all queries for non-platform_admin
4. **Audit Logging**: Log all role changes and permission grants
5. **Permission Caching**: Cache user permissions to avoid DB hits on every request

## Testing Checklist

- [ ] Platform admin can add consumers
- [ ] Consumer admin can add workspace admins
- [ ] Workspace admin can add workspace users
- [ ] Workspace user has correct limited permissions
- [ ] 404 shown for unauthorized routes
- [ ] Public signup creates consumer_admin
- [ ] Invitation emails work correctly
- [ ] Keycloak roles sync with DB roles
- [ ] Permission checks work on all endpoints
- [ ] Frontend navigation shows correct tabs
- [ ] Workspace isolation enforced
- [ ] Migration from old roles works

## Implementation Timeline

- **Day 1-2**: Database schema + migrations
- **Day 3-4**: Backend API + middleware
- **Day 5-6**: Keycloak configuration
- **Day 7-8**: Frontend updates
- **Day 9-10**: Testing + bug fixes

## Rollback Plan

If issues arise:
1. Restore database from backup
2. Revert Keycloak configuration
3. Deploy previous code version
4. Keep detailed migration logs for analysis

---

**Document Version**: 1.0
**Last Updated**: 2026-02-10
**Status**: Ready for Implementation
