# Current Application Architecture

## Overview
The AI Platform is a multi-tenant B2B AI Agent Workflow Platform built with FastAPI, PostgreSQL, and Keycloak for authentication. The architecture follows a modern, role-based access control system with a focus on extensibility and security.

## Core Architecture Components

### 1. Database Layer (PostgreSQL)
- **Models**: SQLAlchemy ORM models with UUID primary keys
- **Row-Level Security (RLS)**: Enforced for multi-tenant isolation
- **Migration System**: Versioned SQL migrations for schema evolution

#### Key Tables:
- **Master Tables** (Global, shared across all tenants):
  - `master_roles`: System-wide roles (platform_admin, consumer_admin, workspace_admin, workspace_user)
  - `master_permission_menu`: System-wide permissions and menu items
  - `master_theme_variants`: Global theme options
  - `master_layout_variants`: Global layout options
  - `builders`: Available AI agent builder types

- **Tenant-Specific Tables** (Per-workspace):
  - `workspaces`: Workspace isolation and configuration
  - `workspace_roles`: Role instances per workspace (maps to master roles)
  - `users`: User accounts with workspace association
  - `agents`: AI agents created per workspace
  - `templates`: Agent templates per workspace
  - `agents`, `executions`, `sessions`: Agent lifecycle
  - `schema_snapshots`, `schema_entities`: Schema intelligence layer
  - `api_keys`: Workspace-specific API access

### 2. Authentication & Authorization
- **Keycloak**: Identity provider for user management
- **JWT Tokens**: For session management
- **Role-Based Access Control (RBAC)**: Four-tier hierarchy
  1. `platform_admin`: Super-admin with access to everything
  2. `consumer_admin`: Consumer-level administrator
  3. `workspace_admin`: Workspace-level administrator
  4. `workspace_user`: Regular workspace user

### 3. Role-Menu Access Control System
The application implements a sophisticated role-menu access control system:

#### Master Permission Model:
- **master_permission_menu**: Contains all possible permissions with:
  - `name`: Permission identifier (e.g., "view_dashboard", "create_agent")
  - `code`: Standardized format (e.g., "agent.create", "dashboard.read")
  - `resource` and `action`: For fine-grained authorization
  - `url_pattern`: For route-based access control
  - `is_menu_item`: Determines if it appears in navigation

#### Role-Permission Mapping:
- **role_permission_menu_mapping**: Links workspace roles to permissions
- Uses `workspace_role_id` (not legacy `role_id`) for tenant isolation
- Each workspace can customize permissions per role instance

#### Menu System:
- **menu_categories**: Top-level navigation groups (home, studio, developer, administration, profile)
- **menu_items**: Individual menu entries linked to permissions
- **role_menu_item_mapping**: Controls menu visibility per role
- Provides fine-grained control over what users see in the UI

### 4. Application Structure
- **Backend**: FastAPI application with async SQLAlchemy
- **Frontend**: Not visible in current codebase (likely separate React/Vue app)
- **Services**: Business logic separated into dedicated service classes
- **Middleware**: Authentication, authorization, and permission checking

### 5. Data Seeding & Initialization
- **seed.py**: Idempotent seeding of master data on application startup
- **setup_menu_system.py**: Automatic menu system configuration
- **Database-first approach**: Schema defined in models, with migrations for evolution

### 6. Current Permissions Structure
The system defines 31 core permissions across 5 main categories:

#### Home Section:
- `view_dashboard` - Dashboard access

#### Studio Section (AI Agents):
- `view_studio`, `view_agents`, `create_agent`, `update_agent`, `delete_agent`, `execute_agent`
- `view_templates`, `manage_templates`, `clone_template`

#### Developer Section:
- `view_developer`, `view_db_config`, `manage_db_config`
- `view_db_schema`, `analyze_schema`, `view_api_key`, `manage_api_key`

#### Administration Section:
- `view_administration`, `view_consumers`, `manage_consumers`
- `view_workspaces`, `manage_workspaces`, `view_users`, `manage_users`
- `manage_user_permissions`, `invite_consumer`, `invite_workspace_admin`, `invite_workspace_user`

#### Profile Section:
- `view_profile`, `manage_theme`

### 7. Role-Based Access Matrix
- **platform_admin**: Has access to all 31 permissions
- **consumer_admin**: 26 permissions (most system access)
- **workspace_admin**: 24 permissions (workspace management focus)
- **workspace_user**: 10 permissions (basic operational access)

### 8. Menu Rendering Logic
The `get_user_menu_items()` function in `auth.py` and `MenuService` in `menu_service.py` work together to:
1. Fetch user's workspace role from database
2. Query all menu items mapped to that role
3. Filter by `is_visible` and `is_active` flags
4. Return only accessible menu items to the frontend

### 9. Current Architecture Benefits
- **Tenant Isolation**: Each workspace is isolated with RLS
- **Extensible Roles**: Custom roles can be created per workspace
- **Fine-Grained Permissions**: Resource.action based permission system
- **Secure by Default**: Platform admin is super-user, others have limited access
- **Flexible UI**: Menu system adapts based on user permissions
- **Scalable**: Designed for multi-tenant SaaS scenarios

### 10. Technical Stack
- **Backend**: Python 3.11, FastAPI, SQLAlchemy, asyncpg
- **Database**: PostgreSQL with RLS
- **Authentication**: Keycloak with JWT
- **Cache**: Redis (optional, for permission caching)
- **Frontend**: Presumably React/Vue (separate codebase)

This architecture provides a robust foundation for a multi-tenant AI platform with sophisticated role-based access control and menu rendering capabilities.