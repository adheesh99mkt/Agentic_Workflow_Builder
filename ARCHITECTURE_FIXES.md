# Architecture Clarification & Critical Fixes

## ✅ Database Architecture (NEW vs LEGACY)

### 🟢 CURRENT (New System - Use These)
```
master_roles (system-wide role templates)
    ↓
workspace_roles (tenant-specific role instances)
    ↓ ↓
    ├── master_role_id FK → master_roles.id
    ├── tenant_id FK → tenants.id
    └── custom_role_name (if custom role)

master_permission_menu (menu items/permissions)

role_permission_menu_mapping (links roles to permissions)
    ├── workspace_role_id FK → workspace_roles.id
    └── permission_id FK → master_permission_menu.id
```

### 🔴 LEGACY (Old System - Deprecated)
```
roles (old tenant-specific roles) ❌
permissions (old permissions) ❌
role_permissions (old mapping) ❌
```

### ⚠️ User Table Hybrid State
```sql
-- User model has BOTH systems:
workspace_role_id → workspace_roles.id (NEW, REQUIRED)
role_id → master_roles.id (LEGACY, database has NOT NULL constraint)
role ENUM (LEGACY)
custom_role_id → roles.id (LEGACY)
```

---

## 🐛 CRITICAL BUG FIXED: User Invite Failing

### Problem
When inviting users, the code wasn't setting:
- `workspace_role_id` (required)
- `role_id` (database has NOT NULL constraint)

This caused:
```
null value in column "role_id" of relation "users" violates not-null constraint
```

### ✅ Fix Applied
**File**: [backend/api/users.py](backend/api/users.py#L408-L477)

**Logic**:
1. If `custom_role_id` provided → lookup that WorkspaceRole
2. Otherwise → lookup system WorkspaceRole for tenant + master_role
3. Set both `workspace_role_id` (required) and `role_id` (backwards compat)

**Code Added**:
```python
# Find appropriate workspace_role for this tenant
workspace_role_id = None
role_id_value = None

if request.custom_role_id:
    # Custom role assignment
    workspace_role = await db.execute(
        select(WorkspaceRole)
        .where(
            WorkspaceRole.id == request.custom_role_id,
            WorkspaceRole.tenant_id == tenant_uuid
        )
    )
    workspace_role_id = workspace_role.id
    role_id_value = workspace_role.master_role_id
else:
    # System role assignment - find workspace_role for tenant
    master_role = await db.execute(
        select(MasterRole).where(MasterRole.name == request.role.value)
    )
    workspace_role = await db.execute(
        select(WorkspaceRole)
        .where(
            WorkspaceRole.tenant_id == tenant_uuid,
            WorkspaceRole.master_role_id == master_role.id,
            WorkspaceRole.is_system_role == True
        )
    )
    workspace_role_id = workspace_role.id
    role_id_value = master_role.id

# Create user with proper role references
new_user = User(
    workspace_role_id=workspace_role_id,  # NEW (required)
    role_id=role_id_value,  # LEGACY (database NOT NULL)
    role=request.role,  # LEGACY enum
    ...
)
```

---

## ⚠️ /roles Endpoint Issue

### Current State
The `/roles/` endpoints use the **LEGACY** `roles` table:
- `GET /roles/` → Returns from `roles` table (probably empty)
- `POST /roles/` → Creates in `roles` table
- `PATCH /roles/{id}` → Updates `roles` table
- `DELETE /roles/{id}` → Deletes from `roles` table

### New System
The `/roles/custom` endpoint creates custom roles in `workspace_roles` table (correct approach).

### Problem
**Frontend calls `GET /roles/`** expecting custom roles, but endpoint returns legacy table data.

### ✅ RECOMMENDED FIX

**Option 1: Update `/roles/` to return WorkspaceRoles (RECOMMENDED)**
```python
@router.get("/", response_model=List[CustomRoleResponse])
async def list_roles(
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    """List custom roles for current tenant"""
    if not current_user.tenant_id:
        raise HTTPException(status_code=400, detail="Tenant context required")

    tenant_uuid = uuid.UUID(current_user.tenant_id)

    # Return custom workspace_roles (not system roles)
    result = await db.execute(
        select(WorkspaceRole)
        .where(
            WorkspaceRole.tenant_id == tenant_uuid,
            WorkspaceRole.is_system_role == False  # Only custom roles
        )
    )
    custom_roles = result.scalars().all()

    # For each custom role, get permission count
    response = []
    for role in custom_roles:
        perms_result = await db.execute(
            select(RolePermissionMenuMapping)
            .where(RolePermissionMenuMapping.workspace_role_id == role.id)
        )
        permission_count = len(perms_result.scalars().all())

        response.append({
            "id": str(role.id),
            "name": role.custom_role_name,
            "description": role.custom_role_description,
            "permissions": [],  # Can populate with menu names if needed
            "permission_count": permission_count
        })

    return response
```

**Option 2: Deprecate `/roles/` and redirect to `/roles/custom`**

---

## 📋 Testing Checklist

### ✅ Test User Invite (FIXED)
```bash
# As tenant_admin, invite new user
POST /api/v1/users/invite
{
  "email": "test@example.com",
  "role": "tenant_user",
  "custom_role_id": null
}

# Should succeed without role_id constraint error
# Verify user has workspace_role_id set
```

### ⚠️ Test Roles Endpoint (NEEDS FIX)
```bash
# Navigate to /roles page in frontend
# Check what GET /api/v1/roles/ returns
# Should return custom workspace_roles, not legacy roles
```

### ✅ Test Consumers/Tenants Pages
Both should work with consumer_admin role after previous fixes.

---

## 🔧 Remaining Work

1. **Update `/roles/` endpoint** to return `workspace_roles` instead of legacy `roles` table
2. **Consider migrating** `role_id` column to nullable in database schema (currently has NOT NULL)
3. **Remove legacy tables** after full migration: `roles`, `permissions`, `role_permissions`
4. **Update frontend** Role interface to match new CustomRoleResponse structure

---

## 📊 Foreign Key Verification

### role_permission_menu_mapping
```sql
workspace_role_id FK → workspace_roles.id  ✅ CORRECT
permission_id FK → master_permission_menu.id  ✅ CORRECT
```

### workspace_roles
```sql
tenant_id FK → tenants.id  ✅ CORRECT
master_role_id FK → master_roles.id  ✅ CORRECT
created_by_user_id FK → users.id  ✅ CORRECT
```

### users
```sql
tenant_id FK → tenants.id  ✅ CORRECT
workspace_role_id FK → workspace_roles.id  ✅ CORRECT (NEW)
role_id FK → master_roles.id  ⚠️ LEGACY (NOT NULL constraint issue)
custom_role_id FK → roles.id  ⚠️ LEGACY (references old table)
```

---

## 🎯 Summary

### ✅ FIXED
1. User invite now sets `workspace_role_id` and `role_id` correctly
2. Auth initialization fixed (from previous session)
3. `/users` endpoint returns complete data (from previous session)

### ⚠️ NEEDS ATTENTION
1. `/roles/` endpoint should return `workspace_roles` not legacy `roles`
2. Database `role_id` column has NOT NULL constraint but should be nullable
3. Legacy tables (`roles`, `permissions`, `role_permissions`) can be deprecated

### 📋 ARCHITECTURE CONFIRMED
- `master_roles` → System role templates ✅
- `workspace_roles` → Tenant role instances ✅
- `master_permission_menu` → Menu/permission definitions ✅
- `role_permission_menu_mapping` → Maps workspace_roles to permissions ✅
