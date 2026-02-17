# Login Flow & Data Model

## ✅ Answer: ONE Common Users Table (Industry Standard)

**ALL users stored in ONE table:** `users`

```sql
CREATE TABLE users (
    id UUID PRIMARY KEY,
    workspace_id UUID REFERENCES workspaces(id),  -- NULL for platform_admin!
    keycloak_id UUID UNIQUE NOT NULL,
    email VARCHAR(255) NOT NULL,
    name VARCHAR(255),
    role user_role_enum NOT NULL,  -- platform_admin, consumer_admin, etc.
    custom_role_id UUID REFERENCES roles(id),
    created_by_user_id UUID REFERENCES users(id),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);
```

---

## 🔐 Login Flow (Step by Step)

### **1. User Clicks "Login"**
```
Frontend → Redirects to Keycloak
```

### **2. Keycloak Authentication**
```
User enters credentials
Keycloak validates
Keycloak generates JWT token containing:
  - sub (user_id / keycloak_id)
  - email
  - resource_access.backend_client.roles
```

### **3. Frontend Gets Token**
```
Keycloak → Redirects back with token
Frontend → Stores in cookie
Frontend → Calls /api/v1/users/me
```

### **4. Backend Validates Token**
```python
# middleware/auth.py

1. Extract token from cookie/header
2. Decode JWT (no signature verification in dev)
3. Extract roles from resource_access.backend_client.roles
4. Filter to only APP_ROLES (platform_admin, consumer_admin, etc.)
5. Create TokenData object with:
   - user_id (from JWT sub)
   - email
   - roles (from JWT)
```

### **5. Backend Looks Up User in Database**
```python
# middleware/auth.py - get_current_user()

1. Query: SELECT * FROM users WHERE keycloak_id = {user_id}

2. If user exists:
   - Add DB role to token roles (merge)
   - Get workspace_id from DB
   - Get custom_role_id if exists
   - Return enhanced TokenData

3. If user NOT exists:
   - For platform_admin: OK (they might not be in DB)
   - For others: Needs onboarding
```

### **6. Check Permissions**
```python
# middleware/auth.py - get_user_permissions()

1. Get base permissions from ROLE_PERMISSIONS dict
2. If platform_admin: return ["*"] (all permissions)
3. If has custom_role_id:
   - Query custom role permissions from DB
   - Merge with base permissions
4. Return final permission list
```

### **7. Grant Access**
```
If user has required permission:
  → Allow access to endpoint
Else:
  → Return 404 (not 403, for security)
```

---

## 📊 Data Model: Who Goes Where?

### **Users Table Structure**

```
┌──────────────────┬─────────────────┬──────────────────────┐
│ Role             │ workspace_id       │ Example              │
├──────────────────┼─────────────────┼──────────────────────┤
│ platform_admin   │ NULL            │ you@sgs.com          │
│ consumer_admin   │ Consumer's      │ icap@icap.com        │
│ workspace_admin     │ Business's      │ joe@restaurant.com   │
│ workspace_user      │ Business's      │ waiter@restaurant.com│
└──────────────────┴─────────────────┴──────────────────────┘
```

### **Workspaces Table Structure**

```
┌──────────────────┬─────────────────┬──────────────────────┐
│ Type             │ consumer_id     │ Example              │
├──────────────────┼─────────────────┼──────────────────────┤
│ Platform         │ NULL            │ Agent Builder HQ     │
│ Consumer         │ NULL            │ ICAP Systems         │
│ Business         │ → Consumer      │ Joe's Restaurant     │
└──────────────────┴─────────────────┴──────────────────────┘
```

---

## 🌳 Complete Example

### **Scenario: You (SGS), ICAP (Consumer), Joe's Restaurant (Business)**

**Users Table:**
```sql
-- You (Platform Admin)
id: uuid-1
keycloak_id: 49e9c9d6-...
email: adheesh.kv@sgstechsolutions.com
role: platform_admin
workspace_id: NULL  ← No workspace!
created_by_user_id: NULL

-- ICAP (Consumer)
id: uuid-2
keycloak_id: abc-123-...
email: admin@icap.com
role: consumer_admin
workspace_id: uuid-workspace-1  ← ICAP's workspace
created_by_user_id: uuid-1  ← Created by you

-- Joe (Workspace Admin)
id: uuid-3
keycloak_id: def-456-...
email: joe@restaurant.com
role: workspace_admin
workspace_id: uuid-workspace-2  ← Joe's Restaurant workspace
created_by_user_id: uuid-2  ← Created by ICAP

-- Waiter (Workspace User)
id: uuid-4
keycloak_id: ghi-789-...
email: waiter@restaurant.com
role: workspace_user
workspace_id: uuid-workspace-2  ← Same as Joe
created_by_user_id: uuid-3  ← Created by Joe
custom_role_id: uuid-custom  ← Custom "Waiter" role
```

**Workspaces Table:**
```sql
-- ICAP Workspace
id: uuid-workspace-1
name: ICAP Systems
consumer_id: NULL  ← Top-level consumer

-- Joe's Restaurant Workspace
id: uuid-workspace-2
name: Joe's Restaurant
consumer_id: uuid-1  ← Links to ICAP's user (consumer)
```

---

## 🔍 Login Queries

### **When you login (platform_admin):**
```sql
-- 1. Check Keycloak
Keycloak returns: roles = ["platform_admin"]

-- 2. Look up in database
SELECT * FROM users WHERE keycloak_id = '49e9c9d6-...';
Result:
  email: adheesh.kv@sgstechsolutions.com
  role: platform_admin
  workspace_id: NULL  ← No workspace!

-- 3. Grant access
Permission check: platform_admin has ["*"] → ALL ACCESS
```

### **When ICAP admin logs in (consumer_admin):**
```sql
-- 1. Keycloak
roles = ["consumer_admin", "workspace_admin", "workspace_user"]  (composite)

-- 2. Database
SELECT * FROM users WHERE keycloak_id = 'abc-123-...';
Result:
  email: admin@icap.com
  role: consumer_admin
  workspace_id: uuid-workspace-1  ← ICAP workspace

-- 3. Context
All queries will be scoped to workspace_id = uuid-workspace-1
Can see: Their workspaces (businesses they manage)
Cannot see: Other consumers' data
```

### **When Joe logs in (workspace_admin):**
```sql
-- 1. Keycloak
roles = ["workspace_admin", "workspace_user"]  (composite)

-- 2. Database
SELECT * FROM users WHERE keycloak_id = 'def-456-...';
Result:
  email: joe@restaurant.com
  role: workspace_admin
  workspace_id: uuid-workspace-2  ← Joe's Restaurant

-- 3. Context
All queries scoped to workspace_id = uuid-workspace-2
Can see: Their employees (workspace_users)
Can manage: Agents, schemas for their restaurant
```

---

## ✅ Why ONE Table is Correct

**Advantages:**
1. ✅ **Simple authentication** - One table to check
2. ✅ **Unified queries** - Easy to get all users
3. ✅ **Relationships** - All FK constraints work
4. ✅ **Keycloak mapping** - One-to-one user mapping
5. ✅ **Standard practice** - Industry standard design
6. ✅ **Role flexibility** - Easy to change user roles

**Alternative (Multiple Tables) - NOT RECOMMENDED:**
```
❌ platform_admins table
❌ consumers table
❌ workspace_admins table
❌ workspace_users table

Problems:
- Complex login (check 4 tables?)
- Duplicate code
- Hard to manage relationships
- Non-standard approach
```

---

## 🎯 Summary

**At Login:**
1. ✅ Keycloak authenticates (WHO they are)
2. ✅ Check ONE users table (Find user by keycloak_id)
3. ✅ Get role from JWT + database (Merge both)
4. ✅ Load permissions based on role
5. ✅ Grant/deny access based on permissions

**Data Model:**
- ✅ **One users table** for all user types
- ✅ **workspace_id = NULL** for platform_admin
- ✅ **workspace_id = workspace** for all others
- ✅ **Role field** determines permissions
- ✅ **Custom roles** add extra permissions for workspace_user

**This is the CORRECT and STANDARD approach!** ✅

---

**Last Updated:** 2026-02-10
**Status:** Production-ready architecture
