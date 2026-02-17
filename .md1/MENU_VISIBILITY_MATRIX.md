# Menu Visibility Matrix

**Last Updated:** 2026-02-12

---

## Role-Based Menu Access

### 1️⃣ **platform_admin** (Business-Level Functionality)
✅ **ALL MENUS** - Complete platform control

| Category | Menu Items |
|----------|------------|
| **Common** | Dashboard |
| **Studio** | Agents, Templates, Library, Executions |
| **Developer** | ✅ Schema, ✅ Database, ✅ API Keys |
| **Administration** | ✅ **Consumers**, Workspaces, Users, Roles |

**Total:** 12 menu items

---

### 2️⃣ **consumer_admin** (B2B Customer Admin)
✅ **Everything EXCEPT Consumers** - Can be assigned later if needed

| Category | Menu Items |
|----------|------------|
| **Common** | Dashboard |
| **Studio** | Agents, Templates, Library, Executions |
| **Developer** | ✅ Schema, ✅ Database, ✅ API Keys |
| **Administration** | ❌ ~~Consumers~~, Workspaces, Users, Roles |

**Total:** 11 menu items

**Restrictions:**
- ❌ Cannot see **Consumers** tab (business-level only)

---

### 3️⃣ **workspace_admin** (Workspace Admin)
✅ **Workspace Management** - No developer tools, no consumers

| Category | Menu Items |
|----------|------------|
| **Common** | Dashboard |
| **Studio** | Agents, Templates, Library, Executions |
| **Developer** | ❌ ~~Schema~~, ❌ ~~Database~~, ❌ ~~API Keys~~ |
| **Administration** | ❌ ~~Consumers~~, Workspaces, Users, Roles |

**Total:** 8 menu items

**Restrictions:**
- ❌ Cannot see **Consumers** (business-level only)
- ❌ Cannot see **Developer menus** (Schema, Database, API Keys)

---

### 4️⃣ **workspace_user** (Employee/End User)
✅ **Basic Access** - Agent execution and viewing only

| Category | Menu Items |
|----------|------------|
| **Common** | Dashboard |
| **Studio** | Agents, Templates, Library, Executions |
| **Developer** | ❌ ~~Schema~~, ❌ ~~Database~~, ❌ ~~API Keys~~ |
| **Administration** | ❌ ~~Consumers~~, ❌ ~~Workspaces~~, ❌ ~~Users~~, ❌ ~~Roles~~ |

**Total:** 5 menu items

**Restrictions:**
- ❌ Cannot see **Consumers** (business-level only)
- ❌ Cannot see **Workspaces** (no workspace management)
- ❌ Cannot see **Users, Roles** (no user management)
- ❌ Cannot see **Developer menus** (Schema, Database, API Keys)

---

## Summary Table

| Menu Item | platform_admin | consumer_admin | workspace_admin | workspace_user |
|-----------|:--------------:|:--------------:|:------------:|:-----------:|
| **Dashboard** | ✅ | ✅ | ✅ | ✅ |
| **Agents** | ✅ | ✅ | ✅ | ✅ |
| **Templates** | ✅ | ✅ | ✅ | ✅ |
| **Library** | ✅ | ✅ | ✅ | ✅ |
| **Executions** | ✅ | ✅ | ✅ | ✅ |
| **Schema** | ✅ | ✅ | ❌ | ❌ |
| **Database** | ✅ | ✅ | ❌ | ❌ |
| **API Keys** | ✅ | ✅ | ❌ | ❌ |
| **Consumers** | ✅ | ❌ | ❌ | ❌ |
| **Workspaces** | ✅ | ✅ | ✅ | ❌ |
| **Users** | ✅ | ✅ | ✅ | ❌ |
| **Roles** | ✅ | ✅ | ✅ | ❌ |
| **Total Menus** | **12** | **11** | **8** | **5** |

---

## Implementation

The menu visibility is controlled by the `seed_menu_permissions.py` script:

**File:** `backend/dev_test_files/seed_menu_permissions.py`

```python
role_permissions = {
    "platform_admin": [
        "Dashboard", "Agents", "Templates", "Library", "Executions",
        "Schema", "Database", "API Keys",
        "Consumers", "Workspaces", "Users", "Roles"  # ALL menus
    ],
    "consumer_admin": [
        "Dashboard", "Agents", "Templates", "Library", "Executions",
        "Schema", "Database", "API Keys",
        "Workspaces", "Users", "Roles"  # No Consumers
    ],
    "workspace_admin": [
        "Dashboard", "Agents", "Templates", "Library", "Executions",
        "Workspaces", "Users", "Roles"  # No Consumers, No Developer menus
    ],
    "workspace_user": [
        "Dashboard", "Agents", "Templates", "Library", "Executions"  # Basic only
    ]
}
```

---

## How to Apply

Run the seed script to update menu permissions:

```bash
cd backend
python dev_test_files/seed_menu_permissions.py
```

This will:
1. Clear existing menu items and mappings
2. Create 12 menu items
3. Map permissions to workspace roles based on the table above

---

## Future Considerations

- If **consumer_admin** needs to see Consumers later, update the seed script and re-run
- Custom roles can be created with specific permission combinations
- Menu visibility is enforced at both backend (API) and frontend (UI) layers
