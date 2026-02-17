# Application Setup Scripts

This directory contains scripts to set up and configure the application database with all necessary default values, tables, and mappings.

## Available Scripts

### 1. `comprehensive_setup.py` - Complete Fresh Setup (RECOMMENDED)
**Use this when:**
- Starting with a completely new/empty database
- Want to reset everything to default configuration
- Setting up the application for the first time

**What it does:**
- Clears all existing data
- Creates ALL base/master tables:
  - Master Roles (4 system roles)
  - Master Permission Menu (21 permissions) 
  - Menu Categories & Items (12 menu items)
  - Master Themes (4 variants)
  - Master Layouts (4 variants)
  - Builders (3 types) - Metadata/config definitions for agent builder engines
  - Default Workspace
  - Workspace Roles
  - Role-Permission Mappings
  - Role-Menu Mappings

**Usage:**
```bash
cd c:\sgs-adheesh\Agentic_Workflow_Builder
python comprehensive_setup.py
```

**Usage:**
### 2. `setup_application.py` - Legacy Complete Fresh Setup
**Use this when:**
- Starting with a completely new/empty database
- Want to reset everything to default configuration
- Setting up the application for the first time

**What it does:**
- Clears all existing data
- Creates master roles (platform_admin, consumer_admin, workspace_admin, workspace_user)
- Creates menu categories (Home, Studio, Developer, Administration, Settings)
- Creates all menu items with proper routing
- Sets up role-menu mappings based on access rules
- Creates a default workspace and platform admin user for testing

**Usage:**
```bash
cd c:\sgs-adheesh\Agentic_Workflow_Builder
python setup_application.py
```

### 3. `setup_menu_roles.py` - Menu and Role Update
**Use this when:**
- You have existing data but want to update menu items and role mappings
- Adding new menu items or modifying access permissions
- Fixing role-menu mapping issues

**What it does:**
- Ensures all master roles exist
- Ensures all menu categories exist
- Ensures all menu items exist
- Updates role-menu mappings based on current access rules

**Usage:**
```bash
cd c:\sgs-adheesh\Agentic_Workflow_Builder
python setup_menu_roles.py
```

## Current Role-Based Access Rules

### Menu Access Permissions:

**Platform Admin** (Highest level):
- Dashboard: ✅
- Agents: ✅
- Templates: ✅
- Developer Menu: ✅ (All items)
- Administration:
  - Consumers: ✅
  - Workspaces: ✅
  - Users: ✅
  - Roles: ✅
- Settings:
  - Profile: ✅
  - Theme: ✅

**Consumer Admin**:
- Dashboard: ✅
- Agents: ✅
- Templates: ✅
- Developer Menu: ✅ (All items)
- Administration:
  - Consumers: ❌
  - Workspaces: ✅
  - Users: ✅
  - Roles: ✅
- Settings:
  - Profile: ✅
  - Theme: ✅

**Workspace Admin**:
- Dashboard: ✅
- Agents: ✅
- Templates: ✅
- Developer Menu: ❌
- Administration:
  - Consumers: ❌
  - Workspaces: ❌
  - Users: ✅
  - Roles: ✅
- Settings:
  - Profile: ✅
  - Theme: ❌

**Workspace User** (Lowest level):
- Dashboard: ✅
- Agents: ✅
- Templates: ✅
- Developer Menu: ❌
- Administration:
  - Consumers: ❌
  - Workspaces: ❌
  - Users: ❌
  - Roles: ❌
- Settings:
  - Profile: ✅
  - Theme: ❌

## User Filtering Logic

### Platform Admin:
- Can see ALL users across ALL workspaces
- No workspace filtering

### Consumer Admin:
- Can see users from their own workspace
- TODO: Implement child workspace logic for managed workspaces

### Workspace Admin:
- Can see only users within their own workspace

### Workspace User & Custom Roles:
- Can see only users within their own workspace

## Future Implementation Goals

The following features are planned but not yet implemented:

1. **Platform Admin Signup** - Separate signup page for platform admins
2. **Consumer Admin Invite Flow** - Platform admin inviting consumer admins
3. **Workspace Admin Invite Flow** - Consumer admin inviting workspace admins
4. **Workspace User Invite Flow** - Workspace admin inviting workspace users
5. **Child Workspace Logic** - Proper hierarchy for consumer-admin managed workspaces

## Troubleshooting

### If you get async database errors:
These scripts handle async database operations properly. If you encounter errors, make sure:
- Your database is running and accessible
- The database connection settings in `backend/config.py` are correct
- You're using Python 3.11 as specified in your environment

### If menu items don't appear:
1. Run `setup_menu_roles.py` to ensure all items and mappings exist
2. Clear your browser cache/cookies
3. Log out and log back in to refresh menu data

### If role access is incorrect:
1. Run `setup_menu_roles.py` to update role-menu mappings
2. Check that users have the correct workspace_role assigned
3. Verify the user's master_role through the database

## Builders Table Explanation

The `builders` table stores **metadata and configuration definitions** for the three agent builder engines, not the actual implementation code. The actual builder logic is decoupled and stored in the `backend/agents/` directory.

### What's Stored in Builders Table:

**Builder Metadata:**
- `name`: Human-readable builder name (e.g., "Report Builder")
- `type`: Builder type enum (report, analyst, domain)
- `version`: Version identifier (e.g., "1.0")
- `status`: Current status (active, deprecated, disabled)
- `description`: Brief description of builder capabilities
- `config_json`: Configuration parameters for the builder
- `capabilities`: List of specific capabilities this builder offers

**Related Builder Versions Table:**
- `prompt_contract`: System prompts and constraints for this builder version
- `validator_contract`: Validation rules and safety checks
- `output_schema`: Expected JSON output format
- `release_notes`: Version-specific documentation

### What's NOT Stored in Database:

The actual **builder implementation logic** is stored in separate Python files:
- `backend/agents/report_builder.py` - Report generation logic
- `backend/agents/analysis_builder.py` - Analysis and detection logic  
- `backend/agents/domain_expert_builder.py` - Domain-specific intelligence

This **decoupled architecture** ensures:
- ✅ Builders can be updated independently
- ✅ New builders can be added without schema changes
- ✅ Version control for builder behavior
- ✅ A/B testing of different builder versions
- ✅ Workspace-specific builder configurations

## Database Structure Overview

The setup creates the following key relationships:

```
MasterRole (system roles)
    ↓
WorkspaceRole (workspace-specific instances of master roles)
    ↓
RoleMenuItemMapping (which menu items each workspace role can access)
    ↓
MenuItem (individual menu items)
    ↓
MenuCategory (grouping of menu items)
```

Each workspace gets its own set of WorkspaceRole instances that inherit from the MasterRole definitions, allowing for workspace-specific customizations while maintaining system-wide role definitions.