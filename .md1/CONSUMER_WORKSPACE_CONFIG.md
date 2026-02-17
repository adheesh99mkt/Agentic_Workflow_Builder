# Consumer-Managed Workspace Configuration

**Feature:** Consumers control database settings and policies for their workspaces
**Status:** ✅ Database layer complete, API layer pending

---

## Problem Statement

**Before:**
When creating a workspace (workspace), hardcoded values were used:
```python
# backend/api/onboarding.py (OLD)
new_workspace = Workspace(
    db_type=DBType.postgresql,  # ❌ HARDCODED
    db_config={"encrypted": encrypt_credentials({})},  # ❌ HARDCODED EMPTY
    ...
)
```

All workspaces got the same database type (PostgreSQL) and empty database config, regardless of their consumer's requirements.

**Issues:**
- ❌ No flexibility for consumers using MySQL, MSSQL, or Oracle
- ❌ Workspaces couldn't access consumer's database
- ❌ No control over workspace naming conventions
- ❌ No template/domain access control per consumer

---

## Solution Architecture

### B2B2B Hierarchy

```
Platform Admin (SGS)
└── Consumer (Acme Corp) ← Configures database & policies
    ├── Workspace 1 (Finance) ← Inherits config
    ├── Workspace 2 (HR) ← Inherits config
    └── Workspace 3 (Sales) ← Inherits config
```

### Consumer Configuration

Consumers (parent workspaces) configure via `workspace_config` JSONB column:

```json
{
  "db_type_allowed": ["postgresql", "mysql"],
  "db_type_default": "postgresql",
  "naming_pattern": "^acme-[a-z0-9-]{3,40}$",
  "naming_prefix": "acme-",
  "naming_suffix": "",
  "allowed_domains": ["finance", "hr", "sales"],
  "allowed_templates": ["template-id-1", "template-id-2"],
  "max_workspaces": 50,
  "auto_inherit_db_config": true
}
```

### Workspace Inheritance

**Auto-Inherit Mode** (`auto_inherit_db_config: true`):
- ✅ Workspace automatically gets parent's `db_type`
- ✅ Workspace automatically gets parent's `db_config`
- ✅ No configuration required from workspace admin

**Custom Mode** (`auto_inherit_db_config: false`):
- Workspace must choose from `db_type_allowed` list
- Workspace can provide custom `db_config`
- Useful for workspaces with separate databases

---

## Database Schema

### Migration: `003_consumer_workspace_config.sql`

**New Columns:**
```sql
ALTER TABLE workspaces ADD COLUMN is_consumer BOOLEAN DEFAULT false;
ALTER TABLE workspaces ADD COLUMN workspace_config JSONB DEFAULT '{}';
```

**Triggers:**
1. **`enforce_workspace_db_type`** - Validates workspace db_type against parent's allowed types
2. **`enforce_workspace_naming`** - Validates workspace slug matches parent's naming rules

**Views:**
```sql
CREATE VIEW consumer_workspace_overview AS
SELECT
    c.id AS consumer_id,
    c.name AS consumer_name,
    c.workspace_config,
    COUNT(w.id) AS workspace_count,
    c.workspace_config->>'max_workspaces' AS max_workspaces_allowed,
    ...
FROM workspaces c
LEFT JOIN workspaces w ON w.parent_workspace_id = c.id
WHERE c.is_consumer = true
GROUP BY c.id
```

---

## Implementation Details

### 1. Consumer Creation

When platform_admin creates a consumer:

```python
# POST /api/v1/consumers
consumer = Workspace(
    name="Acme Corp",
    slug="acme-corp",
    is_consumer=True,
    parent_workspace_id=None,  # No parent = consumer
    db_type=DBType.postgresql,
    db_config={"host": "db.acme.com", "port": 5432, ...},
    workspace_config={
        "db_type_allowed": ["postgresql"],
        "db_type_default": "postgresql",
        "naming_prefix": "acme-",
        "naming_pattern": "^acme-[a-z0-9-]{3,40}$",
        "allowed_domains": ["finance", "hr"],
        "max_workspaces": 50,
        "auto_inherit_db_config": True
    }
)
```

### 2. Workspace Creation

When consumer_admin creates a workspace:

```python
# POST /api/v1/workspaces
workspace = Workspace(
    name="Acme Finance",
    slug="acme-finance",  # Must match parent's naming_pattern
    parent_workspace_id=consumer.id,
    # db_type and db_config automatically inherited via trigger!
)

# After trigger execution:
# workspace.db_type = "postgresql" (inherited from parent)
# workspace.db_config = {"host": "db.acme.com", ...} (inherited from parent)
```

**Validation:**
- ✅ Slug matches `naming_pattern`: `^acme-[a-z0-9-]{3,40}$` ✅
- ✅ Slug starts with `naming_prefix`: `acme-` ✅
- ✅ `db_type` inherited from parent ✅
- ✅ `db_config` inherited from parent ✅

### 3. Template Access Control

When workspace users browse templates:

```python
# GET /api/v1/templates
# Filter templates based on parent's allowed_domains

allowed_domains = workspace.parent.workspace_config.get("allowed_domains", [])
allowed_templates = workspace.parent.workspace_config.get("allowed_templates", [])

# Show only templates matching allowed domains OR explicitly allowed template IDs
templates = [
    t for t in all_templates
    if t.domain in allowed_domains or t.id in allowed_templates
]
```

---

## API Endpoints (To Be Implemented)

### Consumer Management (Platform Admin Only)

```http
# Create consumer
POST /api/v1/consumers
{
  "name": "Acme Corp",
  "slug": "acme-corp",
  "db_type": "postgresql",
  "db_config": { ... },
  "workspace_config": { ... }
}

# Update consumer workspace config
PUT /api/v1/consumers/{id}/workspace-config
{
  "db_type_allowed": ["postgresql", "mysql"],
  "naming_prefix": "acme-",
  "max_workspaces": 100
}

# List all consumers
GET /api/v1/consumers

# Get consumer with workspaces
GET /api/v1/consumers/{id}
```

### Workspace Management (Consumer Admin)

```http
# Create workspace under consumer
POST /api/v1/workspaces
{
  "name": "Finance Division",
  "slug": "acme-finance",  # Must match parent's naming rules
  "parent_workspace_id": "consumer-uuid"
}

# List workspaces under consumer
GET /api/v1/consumers/{id}/workspaces
```

---

## Frontend Changes Needed

### 1. Consumers Page (Platform Admin)

**Location:** `frontend/src/pages/Consumers.tsx`

**Features:**
- ✅ Table showing all consumers
- ✅ Workspace count per consumer
- ✅ Database type per consumer
- ✅ Edit consumer workspace config
- ✅ View consumer's workspaces

**UI:**
```tsx
<Table
  columns={[
    { key: 'name', header: 'Consumer Name', sortable: true },
    { key: 'db_type', header: 'Database Type', accessor: (row) => <Badge>{row.db_type}</Badge> },
    { key: 'workspace_count', header: 'Workspaces', sortable: true },
    { key: 'max_workspaces', header: 'Max Allowed', sortable: true },
    { key: 'status', header: 'Status', accessor: (row) => <Badge variant={row.status === 'active' ? 'success' : 'secondary'}>{row.status}</Badge> },
  ]}
  data={consumers}
  keyExtractor={(c) => c.id}
  onRowClick={(c) => navigate(`/consumers/${c.id}`)}
/>
```

### 2. Consumer Detail Page

**Location:** `frontend/src/pages/ConsumerDetail.tsx`

**Tabs:**
1. **Overview** - Consumer info, database config
2. **Workspaces** - List of child workspaces
3. **Configuration** - Workspace config editor
4. **Usage** - Metrics and billing

### 3. Workspace Creation Form

**Update:** `frontend/src/pages/Workspaces.tsx`

**Changes:**
- ✅ Show parent consumer's naming rules
- ✅ Validate slug against pattern client-side
- ✅ Auto-fill prefix/suffix
- ✅ Hide database config fields (inherited from parent)
- ✅ Show allowed domains

---

## Role-Based Menu Visibility

### Current Issue

**Problem:** workspace_admin sees developer tabs they shouldn't access

**Solution:** Filter menu items based on role permissions

### Menu Visibility Matrix

| Tab | platform_admin | consumer_admin | workspace_admin | workspace_user |
|-----|----------------|----------------|--------------|-------------|
| **Dashboard** | ✅ | ✅ | ✅ | ✅ |
| **Agents** | ✅ | ✅ | ✅ | ✅ |
| **Templates** | ✅ | ✅ | ✅ | ❌ |
| **Executions** | ✅ | ✅ | ✅ | ✅ |
| **Consumers** | ✅ | ❌ | ❌ | ❌ |
| **Workspaces/Workspaces** | ✅ | ✅ | ❌ | ❌ |
| **Users** | ✅ | ✅ | ✅ | ❌ |
| **Roles** | ✅ | ✅ | ✅ | ❌ |
| **Schema** | ✅ | ✅ | ✅ | ❌ |
| **Settings** | ✅ | ✅ | ✅ | ✅ (own settings only) |
| **Developer Tools** | ✅ | ❌ | ❌ | ❌ |
| **Monitoring** | ✅ | ✅ | ❌ | ❌ |

### Implementation

**Update:** `frontend/src/components/layout/Sidebar.tsx`

```tsx
// Filter menu items based on user's role permissions
const visibleMenuItems = user.menuItems.filter(item => {
  // menu_items already filtered by backend based on role permissions
  return true;
});

// OR manually filter if not using backend menu_items:
const canViewItem = (item: MenuItem) => {
  if (item.category === 'developer') {
    return user.roles.includes('platform_admin');
  }
  if (item.category === 'management') {
    return user.roles.includes('platform_admin') || user.roles.includes('consumer_admin');
  }
  // Check against user's permissions from workspace_role
  return user.workspace_role?.permissions?.some(p => p.url_pattern === item.url_pattern);
};
```

---

## Testing Checklist

### Database Triggers

- [ ] Create consumer with workspace_config
- [ ] Create workspace under consumer (auto-inherit mode)
- [ ] Verify workspace gets parent's db_type
- [ ] Verify workspace gets parent's db_config
- [ ] Try creating workspace with invalid slug (should fail with naming pattern error)
- [ ] Try creating workspace without prefix (should fail)
- [ ] Try creating consumer with no workspace_config (should get defaults)

### API Endpoints

- [ ] POST /api/v1/consumers - Create consumer
- [ ] GET /api/v1/consumers - List all consumers
- [ ] GET /api/v1/consumers/{id} - Get consumer details
- [ ] PUT /api/v1/consumers/{id}/workspace-config - Update config
- [ ] GET /api/v1/consumers/{id}/workspaces - List workspaces
- [ ] POST /api/v1/workspaces - Create workspace (inherits parent config)

### Frontend

- [ ] Consumers page shows all consumers
- [ ] Can click consumer to see details
- [ ] Can edit consumer workspace config
- [ ] Workspace creation form validates naming pattern
- [ ] workspace_admin doesn't see developer tabs
- [ ] Menu items filtered based on role permissions

---

## Migration Path

### Step 1: Apply Database Migration ✅

```bash
cd backend
psql -U postgres -d your_database -f migrations/003_consumer_workspace_config.sql
```

### Step 2: Update Onboarding API (Pending)

Modify `backend/api/onboarding.py` to inherit db_type and db_config from parent.

### Step 3: Create Consumer API Endpoints (Pending)

Create `backend/api/consumers.py` with CRUD endpoints.

### Step 4: Build Consumers Page (Pending)

Create `frontend/src/pages/Consumers.tsx` using new Table component.

### Step 5: Update Menu Visibility (Pending)

Filter sidebar menu items based on role permissions.

---

## Next Steps

1. **Apply migration:** Run `003_consumer_workspace_config.sql`
2. **Create Consumer API:** Implement `/api/v1/consumers` endpoints
3. **Build Consumers Page:** Create frontend page with Table component
4. **Update Onboarding:** Modify workspace creation to inherit from parent
5. **Filter Menu Items:** Hide developer tabs from workspace_admin

---

**Status:** Database layer complete ✅ | API layer pending ⏳ | Frontend pending ⏳
