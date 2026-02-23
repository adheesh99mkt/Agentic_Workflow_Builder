"""
SQLAlchemy models for AI Platform
Maps to PostgreSQL tables with RLS

Enterprise B2B Multi-Workspace(workspace) AI Agent Workflow Platform
Aligned with Architecture Blueprint:
- B2B Multi-consumers (B2B customers (consumer_admin) 
    -who are going to embed Agentic AI workflow Builder)
- B2B2B Multi-tenancy (SaaS customers that emebed Agentic Builder (workspace_admin) 
    -who buy Saas that co-orporated with Agentic AI workflow Builder)
- Builder engine system (decoupled, versioned)
- Schema intelligence layer
- Template system (DB-driven, semantic)
- Validator & governance layer
- Execution & runtime layer
- Observability & audit
- Embedding & integration
"""

from sqlalchemy import Column, String, Integer, Boolean, DateTime, Text, Enum, ForeignKey, DECIMAL, Float, Index
from sqlalchemy.dialects.postgresql import UUID, JSONB, INET
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from ..database import Base
import uuid
import enum


# ============================================================
# ENUMS
# ============================================================

class WorkspaceStatus(str, enum.Enum):
    active = "active" #proper workspace
    suspended = "suspended" #due to some illegal behaviour , platform admin or consumer admin can suspend and send a mail with details
    inactive = "inactive"   #when  deactivate workspace through profile settings page inactive -> no login possible for that workspace


class DBType(str, enum.Enum):
    postgresql = "postgresql"
    mysql = "mysql"
    mssql = "mssql"
    oracle = "oracle"


class AgentStatus(str, enum.Enum):
    draft = "draft"
    active = "active"
    paused = "paused"
    archived = "archived"


class ExecutionStatus(str, enum.Enum):
    pending = "pending"
    running = "running"
    completed = "completed"
    failed = "failed"
    cancelled = "cancelled"


class UserRole(str, enum.Enum):
    """
    Role hierarchy:
    platform_admin (realm role) - Agent Builder owners
    └── consumer_admin (client (backend-client) role) - App integrators (e.g., ICAP)
        └── workspace_admin (client (backend-client) role) - Businesses/organizations
            └── workspace_user (client (backend-client) role) - Employees

    Legacy roles kept for migration:
    - workspace_analyst, workspace_viewer (will be migrated to workspace_user)
    """
    platform_admin = "platform_admin"
    consumer_admin = "consumer_admin"        # New : Consumer of B2B
    workspace_admin = "workspace_admin"      # Primary : Admin of each workspace (workspace)                                            
    workspace_user = "workspace_user"        # Secondary : Userswithin each workspace level workspace (user)



class BuilderType(str, enum.Enum):
    report = "report"
    analyst = "analyst"
    domain = "domain"


class DataSourceType(str, enum.Enum):
    db = "db"
    json = "json"
    csv = "csv"
    api = "api"



class RelationshipType(str, enum.Enum):
    one_to_one = "one_to_one"
    one_to_many = "one_to_many"
    many_to_many = "many_to_many"


class ValidationStatus(str, enum.Enum):
    pending = "pending"
    valid = "valid"
    invalid = "invalid"
    warning = "warning"


class SessionStatus(str, enum.Enum):
    active = "active"
    completed = "completed"
    abandoned = "abandoned"
    
    def __str__(self):
        return self.value


class SessionType(str, enum.Enum):
    creation = "creation"
    refinement = "refinement" 
    execution = "execution"
    
    def __str__(self):
        return self.value


class SeverityLevel(str, enum.Enum):
    critical = "critical"
    high = "high"
    medium = "medium"
    low = "low"
    info = "info"


class ColorThemeBundleType(str, enum.Enum):
    """Color theme options for UI customization."""
    light = "light"
    dark = "dark"
    auto = "auto"
    high_contrast = "high_contrast"
    blue_light = "blue_light"
    nord = "nord"
    solarized_light = "solarized_light"
    solarized_dark = "solarized_dark"
    dracula = "dracula"
    monokai = "monokai"


class LayoutVariants(str, enum.Enum):
    """Layout variants options for UI structure customization."""
    modern = "modern"
    compact = "compact"
    spacious = "spacious"
    classic = "classic"
    minimal = "minimal"
    data_dense = "data_dense"


class HTTPMethodEnum(str, enum.Enum):
    GET = "GET"
    POST = "POST"
    PUT = "PUT"
    PATCH = "PATCH"
    DELETE = "DELETE"
    ALL = "ALL"

class PermissionActionEnum(str, enum.Enum):
    READ = "read"
    CREATE = "create"
    UPDATE = "update"
    DELETE = "delete"
    PATCH = "patch"
    EXECUTE = "execute"

class ResourceEnum(str, enum.Enum):
    DASHBOARD = "dashboard"
    STUDIO = "studio"
    LIABRARY = "library"
    AGENT = "agent"
    WORKFLOW = "workflow"
    
    USER = "user"
    ROLE = "role"


class MasterThemeVariant(Base):
    """
    Global master theme definitions.
    System-level themes available to all workspaces.
    """
    __tablename__ = "master_theme_variants"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    name = Column(String(100), unique=True, nullable=False)
    display_name = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)

    color_theme_bundle_type = Column(
        Enum(ColorThemeBundleType, name="color_theme_bundle_enum"),
        nullable=False,
        default=ColorThemeBundleType.light,
    )

    # IMPORTANT: use dict, not string "{}"
    color_theme_bundle_config = Column(
        JSONB,
        nullable=False,
        default=dict,
        server_default="{}",
    )

    is_system_ui = Column(Boolean, default=True)
    is_active = Column(Boolean, default=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
    )

    # Relationships
    profile_settings = relationship(
        "ProfileSetting",
        back_populates="theme",
        cascade="all",
    )




class MasterLayoutVariant(Base):
    """
    Global layout variants.
    System-level layouts available to all workspaces.
    """
    __tablename__ = "master_layout_variants"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    name = Column(String(100), unique=True, nullable=False)
    display_name = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)

    layout_variant = Column(
        Enum(LayoutVariants, name="layout_variant_enum"),
        nullable=False,
        default=LayoutVariants.classic,
    )

    # IMPORTANT: use dict, not string "{}"
    layout_variant_config = Column(
        JSONB,
        nullable=False,
        default=dict,
        server_default="{}",
    )

    is_system_ui = Column(Boolean, default=True)
    is_active = Column(Boolean, default=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
    )

    # Relationships
    profile_settings = relationship(
        "ProfileSetting",
        back_populates="layout",
        cascade="all",
    )


class ProfileSetting(Base):
    """
    Workspace-level profile settings.
    Combines a selected MasterThemeVariant + MasterLayoutVariant
    with optional overrides.
    """
    __tablename__ = "profile_settings"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    name = Column(String(100), nullable=False)
    display_name = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)

    # Selected master theme + layout
    theme_id = Column(
        UUID(as_uuid=True),
        ForeignKey("master_theme_variants.id", ondelete="CASCADE"),
        nullable=False,
    )

    layout_id = Column(
        UUID(as_uuid=True),
        ForeignKey("master_layout_variants.id", ondelete="CASCADE"),
        nullable=False,
    )

    # Optional overrides
    color_config = Column(JSONB, server_default="{}", default=dict)
    layout_config = Column(JSONB, server_default="{}", default=dict)

    is_system_ui = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True)

    preview_image_url = Column(Text)

    # Belongs to workspace
    workspace_id = Column(
        UUID(as_uuid=True),
        ForeignKey("workspaces.id", ondelete="CASCADE"),
        nullable=False,
    )

    created_by_user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
    )

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
    )

    # ==========================================================
    # Relationships
    # ==========================================================

    # ✅ FIXED — must match Workspace.profile_settings
    workspace = relationship(
        "Workspace",
        back_populates="profile_settings",
    )

    theme = relationship(
    "MasterThemeVariant",
    back_populates="profile_settings",
    )
    layout = relationship(
    "MasterLayoutVariant",
    back_populates="profile_settings",
    )


    created_by = relationship("User")

    __table_args__ = (
        Index("ix_profile_settings_workspace", "workspace_id"),
        Index("ix_profile_settings_active", "is_active"),
    )






# ============================================================
# 1. ROLE & PERMISSION SYSTEM (UUID-Based)
# ============================================================

class MasterRole(Base):
    """
    Master role table with UUID primary keys.

    Contains:
    - 4 system roles (platform_admin, consumer_admin, workspace_admin, workspace_user)
    - Custom roles created by admins per workspace

    Replaces enum-based roles with database records for extensibility.
    """
    __tablename__ = "master_roles"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(100), unique=True, nullable=False)  # Unique role name
    display_name = Column(String(100), nullable=False)  # User-friendly name
    description = Column(Text)
    keycloak_role_name = Column(String(100), unique=True, nullable=False)  # Maps to Keycloak
    is_system_role = Column(Boolean, default=False)  # TRUE for 4 default roles
    hierarchy_level = Column(Integer, nullable=False)  # 1=platform_admin, 2=consumer_admin, 3=workspace_admin, 4=workspace_user

    # For custom roles: which workspace owns this role
    workspace_id = Column(UUID(as_uuid=True), ForeignKey("workspaces.id"
, ondelete="CASCADE"))

    # Who created this custom role (for audit)
    created_by_user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"))

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    users = relationship("User", back_populates="master_role", foreign_keys="User.auth_role_id")
    workspace_roles = relationship("WorkspaceRole", back_populates="master_role")
    workspace = relationship("Workspace")





class MasterPermissionMenu(Base):
    """
    Permission menu table with URLs and menu metadata.

    Contains all system permissions with:
    - URL patterns for route matching
    - HTTP methods
    - Menu visibility flags
    - Display metadata (icon, sort order)
    """
    __tablename__ = "master_permission_menu"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(100), unique=True, nullable=False)  # Permission identifier
    display_name = Column(String(100), nullable=False)  # User-friendly name
    description = Column(Text)
    menu_category = Column(String(50))  # 'management', 'agents', 'analytics', 'settings'
    url_pattern = Column(Text, nullable=False)  # '/api/v1/agents/*'
    http_method = Column(String(10), default='GET')  # GET, POST, PUT, DELETE, ALL
    is_menu_item = Column(Boolean, default=False)  # Shows in navigation
    icon = Column(String(50))  # Icon name for frontend
    sort_order = Column(Integer, default=0)  # Menu display order (no unique - allows nested trees)

    # Standard permission identity: <resource>.<action> (e.g., agent.create)
    code = Column(String(150), unique=True, nullable=True, index=True)  # "agent.create"
    resource = Column(String(50), nullable=True)  # "agent"
    action = Column(String(50), nullable=True)  # "create"

    # For nested menus
    parent_menu_id = Column(UUID(as_uuid=True), ForeignKey("master_permission_menu.id", ondelete="CASCADE"))

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    roles = relationship("RolePermissionMenuMapping", back_populates="permission", cascade="all, delete-orphan")
    parent_menu = relationship("MasterPermissionMenu", remote_side=[id], backref="sub_menus")


class WorkspaceRole(Base):
    """
    Workspace-scoped role instances for multi-workspace isolation.

    Architecture:
    - System roles: References master_roles with custom_role_name = NULL
    - Custom roles: References base master_role + custom_role_name + extra permissions

    Each workspace (workspace) has:
    - 4 system role instances (referencing the 4 master_roles)
    - N custom roles created by admins

    This ensures perfect multi-workspace isolation:
    - Custom roles in Workspace A are invisible to Workspace B
    """
    __tablename__ = "workspace_roles"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    workspace_id = Column(UUID(as_uuid=True), ForeignKey("workspaces.id"
, ondelete="CASCADE"), nullable=False)

    # References base role (ALWAYS set for both system and custom roles)
    master_role_id = Column(UUID(as_uuid=True), ForeignKey("master_roles.id", ondelete="RESTRICT"))

    # For custom roles only
    custom_role_name = Column(String(100))
    custom_role_description = Column(Text)

    is_system_role = Column(Boolean, default=False)
    created_by_user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    workspace = relationship("Workspace", back_populates="workspace_roles")
    master_role = relationship("MasterRole", back_populates="workspace_roles")
    users = relationship("User", back_populates="workspace_role", foreign_keys="User.workspace_role_id")
    permissions = relationship("RolePermissionMenuMapping", back_populates="workspace_role", cascade="all, delete-orphan")

    __table_args__ = (
        Index('ix_workspace_roles_workspace', 'workspace_id'),
        Index('ix_workspace_roles_master', 'master_role_id'),
    )


class RolePermissionMenuMapping(Base):
    """
    Many-to-many mapping between workspace_roles and permissions.

    Updated for workspace-based architecture:
    - Maps workspace_role_id (not master role) to permissions
    - Enables per-workspace permission customization
    """
    __tablename__ = "role_permission_menu_mapping"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    workspace_role_id = Column(UUID(as_uuid=True), ForeignKey("workspace_roles.id", ondelete="CASCADE"), nullable=False)
    permission_id = Column(UUID(as_uuid=True), ForeignKey("master_permission_menu.id", ondelete="CASCADE"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    workspace_role = relationship("WorkspaceRole", back_populates="permissions")
    permission = relationship("MasterPermissionMenu", back_populates="roles")

    __table_args__ = (
        Index('ix_role_permission_mapping_unique', 'workspace_role_id', 'permission_id', unique=True),
    )


# ============================================================
# 1. CORE IDENTITY & TENANCY (B2B2B)
# ============================================================

class Workspace(Base):
    """
    Workspace model with hierarchical multi-tenancy support.
    """
    __tablename__ = "workspaces"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    organisation_name = Column(String(255), nullable=True)
    slug = Column(String(100), unique=True, nullable=False)

    status = Column(
        Enum(WorkspaceStatus, name="workspace_status_enum"),
        nullable=False,
        default=WorkspaceStatus.active,
    )

    plan_type = Column(String(50), default="standard")

    # Hierarchy
    parent_workspace_id = Column(
        UUID(as_uuid=True),
        ForeignKey("workspaces.id", ondelete="SET NULL"),
        nullable=True,
    )

    # Admin
    admin_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )

    # DB Connection
    db_type = Column(Enum(DBType, name="db_type_enum"), nullable=True)
    db_config = Column(JSONB, nullable=True)

    # Schema
    schema_metadata = Column(JSONB, nullable=True)
    schema_version = Column(Integer, default=1)

    # Consumer
    is_consumer = Column(Boolean, default=False)
    workspace_config = Column(JSONB, server_default="{}")

    # ✅ Selected Theme & Layout (Foreign Keys)
    theme_id = Column(
        UUID(as_uuid=True),
        ForeignKey("master_theme_variants.id", ondelete="SET NULL"),
        nullable=True,
    )

    layout_id = Column(
        UUID(as_uuid=True),
        ForeignKey("master_layout_variants.id", ondelete="SET NULL"),
        nullable=True,
    )

    # Settings
    settings = Column(JSONB, server_default="{}")
    mcp_config = Column(JSONB, server_default="{}")

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True),
                        server_default=func.now(),
                        onupdate=func.now())

    # ==========================================================
    # Relationships
    # ==========================================================

    users = relationship(
        "User",
        back_populates="workspace",
        foreign_keys="User.workspace_id",
        cascade="all, delete-orphan",
    )

    # ✅ Profile settings (workspace-specific theme/layout configs)
    profile_settings = relationship(
        "ProfileSetting",
        back_populates="workspace",
        cascade="all, delete-orphan",
    )

    workspace_roles = relationship(
        "WorkspaceRole",
        back_populates="workspace",
        cascade="all, delete-orphan",
    )

    policy_rules = relationship(
        "PolicyRule",
        back_populates="workspace",
        cascade="all, delete-orphan",
    )

    template_clones = relationship(
        "WorkspaceTemplateClone",
        back_populates="workspace",
        cascade="all, delete-orphan",
    )

    agents = relationship(
        "Agent",
        back_populates="workspace",
        cascade="all, delete-orphan",
    )

    executions = relationship(
        "AgentExecution",
        back_populates="workspace",
        cascade="all, delete-orphan",
    )

    sessions = relationship(
        "AgentSession",
        back_populates="workspace",
        cascade="all, delete-orphan",
    )

    data_sources = relationship(
        "WorkspaceDataSource",
        back_populates="workspace",
        cascade="all, delete-orphan",
    )

    schema_snapshots = relationship(
        "SchemaSnapshot",
        back_populates="workspace",
        cascade="all, delete-orphan",
    )

    schema_versions = relationship(
        "WorkspaceSchemaVersion",
        back_populates="workspace",
        cascade="all, delete-orphan",
    )

    api_keys = relationship(
        "ApiKey",
        back_populates="workspace",
        cascade="all, delete-orphan",
    )



class User(Base):
    """
    Application user with Keycloak identity mapping.

    Role Architecture (Workspace-Based):
    - PRIMARY: workspace_role_id → workspace_roles (per-workspace role instance)
    - LEGACY: role_id → master_roles (kept for backward compatibility)

    workspace_id is nullable for platform_admin users who don't belong to any workspace.
    All other users (consumer_admin, workspace_admin, workspace_user) must have a workspace.
    """
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    workspace_id = Column(UUID(as_uuid=True), ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=True)  # NULL for platform_admin
    keycloak_id = Column(UUID(as_uuid=True), unique=True, nullable=False)
    email = Column(String(255), nullable=False)
    name = Column(String(255))

    # PRIMARY: Workspace-based role system (post-migration)
    workspace_role_id = Column(UUID(as_uuid=True), ForeignKey("workspace_roles.id", ondelete="RESTRICT"), nullable=False)

    # LEGACY: Direct master_role reference (deprecated after workspace migration)
    auth_role_id = Column(UUID(as_uuid=True), ForeignKey("master_roles.id", ondelete="RESTRICT"), nullable=True)

    # LEGACY: Enum-based role (will be removed in future)
    auth_role = Column(Enum(UserRole, name='user_role_enum'))

    # Theme selection
    
    # Hierarchy tracking: who created/invited this user
    created_by_user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"))
    is_active = Column(Boolean, default=True)
    email_verified = Column(Boolean, default=False) 
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    workspace = relationship("Workspace", foreign_keys=[workspace_id], back_populates="users")
    workspace_role = relationship("WorkspaceRole", back_populates="users", foreign_keys=[workspace_role_id])
    master_role = relationship("MasterRole", back_populates="users", foreign_keys=[auth_role_id])
    
    created_agents = relationship("Agent", back_populates="creator")
    executions = relationship("AgentExecution", back_populates="user")
    sessions = relationship("AgentSession", back_populates="user")


# ============================================================
# workspaceMembership table removed (was unused)
# Purpose: Would allow users to belong to multiple workspaces with different roles
# Current Reality: Users have direct workspace_id assignment (one workspace per user)
# Future: If cross-workspace access is needed, can be re-added
# ============================================================


# ============================================================
# 2. AUTHORIZATION & POLICY LAYER
# ============================================================
# LEGACY TABLES REMOVED: Role, Permission, RolePermission
# Use WorkspaceRole, MasterPermissionMenu, RolePermissionMenuMapping instead
# ============================================================

class PolicyRule(Base):
    """
    Controls which builders, templates, and domains are allowed per workspace.
    Supports fine-grained access control.
    """
    __tablename__ = "policy_rules"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    workspace_id = Column(UUID(as_uuid=True), ForeignKey("workspaces.id"
, ondelete="CASCADE"), nullable=False)
    scope = Column(String(50), nullable=False)  # 'builder', 'template', 'agent', 'domain'
    resource_id = Column(UUID(as_uuid=True))
    condition_json = Column(JSONB, server_default='{}')
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    workspace = relationship("Workspace", back_populates="policy_rules")


# ============================================================
# 3. BUILDER ENGINE SYSTEM (Decoupled, Versioned)
# ============================================================

class Builder(Base):
    """
    Defines available builder engines (Report, Analyst, Domain Expert).

    Builders are decoupled, versioned, and plugin-based.
    They exist at the same hierarchy level and never call each other.
    """
    __tablename__ = "builders"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(100), nullable=False)
    type = Column(Enum(BuilderType, name='builder_type_enum'), nullable=False)
    version = Column(String(20), nullable=False, default="1.0")
    status = Column(String(50), nullable=False, default="active")  # active, deprecated, disabled
    description = Column(Text)
    config_json = Column(JSONB, server_default='{}')
    capabilities = Column(JSONB, server_default='[]')  # List of capability strings
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    versions = relationship("BuilderVersion", back_populates="builder", cascade="all, delete-orphan")


class BuilderVersion(Base):
    """
    Versioned builder configs for hot-swapping and controlled upgrades.
    Stores prompt contracts and validator contracts per version.
    """
    __tablename__ = "builder_versions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    builder_id = Column(UUID(as_uuid=True), ForeignKey("builders.id", ondelete="CASCADE"), nullable=False)
    version_number = Column(String(20), nullable=False)
    prompt_contract = Column(JSONB, nullable=False)  # System prompt and constraints
    validator_contract = Column(JSONB, nullable=False)  # Validation rules
    output_schema = Column(JSONB)  # Expected output format
    release_notes = Column(Text)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    builder = relationship("Builder", back_populates="versions")

    __table_args__ = (
        Index('ix_builder_version_unique', 'builder_id', 'version_number', unique=True),
    )


# ============================================================
# 4. TEMPLATE SYSTEM (Domain Backbone)
# ============================================================

class Template(Base):
    """
    Semantic templates - schema-agnostic, intent-driven.
    Templates NEVER store SQL, table names, or column names.
    """
    __tablename__ = "templates"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    domain = Column(String(100), nullable=False)  # fintech, retail, healthcare, etc.
    category = Column(String(100), nullable=False)  # reporting, monitoring, analysis
    description = Column(Text)
    intent_json = Column(JSONB, nullable=False)  # Business intent specification
    logic_structure_json = Column(JSONB, server_default='{}')  # Logic steps
    constraints_json = Column(JSONB, server_default='{}')  # Business constraints
    output_format = Column(String(50), default="report")  # report, dashboard, alert
    version = Column(String(20), default="1.0")
    is_system_template = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    versions = relationship("TemplateVersion", back_populates="template", cascade="all, delete-orphan")
    clones = relationship("WorkspaceTemplateClone", back_populates="template")


class TemplateVersion(Base):
    """Version history for templates."""
    __tablename__ = "template_versions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    template_id = Column(UUID(as_uuid=True), ForeignKey("templates.id", ondelete="CASCADE"), nullable=False)
    version_number = Column(String(20), nullable=False)
    definition_json = Column(JSONB, nullable=False)
    migration_notes = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    template = relationship("Template", back_populates="versions")


class WorkspaceTemplateClone(Base):
    """
    When a workspace clones a template for customization.
    Links template to the agent created from it.
    """
    __tablename__ = "workspace_template_clones"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    workspace_id = Column(UUID(as_uuid=True), ForeignKey("workspaces.id"
, ondelete="CASCADE"), nullable=False)
    template_id = Column(UUID(as_uuid=True), ForeignKey("templates.id", ondelete="CASCADE"), nullable=False)
    customized_definition_json = Column(JSONB)
    created_agent_id = Column(UUID(as_uuid=True), ForeignKey("agents.id", ondelete="SET NULL"))
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    workspace = relationship("Workspace", back_populates="template_clones")
    template = relationship("Template", back_populates="clones")
    agent = relationship("Agent")


# ============================================================
# 5. AGENT LIFECYCLE LAYER
# ============================================================

class Agent(Base):
    """AI agent workflow with full lifecycle tracking."""
    __tablename__ = "agents"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    workspace_id = Column(UUID(as_uuid=True), ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False)
    builder_id = Column(UUID(as_uuid=True), ForeignKey("builders.id", ondelete="SET NULL"))
    template_id = Column(UUID(as_uuid=True), ForeignKey("templates.id", ondelete="SET NULL"))
    engine_type = Column(String(50), nullable=False)  # 'report', 'analysis', 'domain'
    engine_version = Column(String(20), nullable=False, default="1.0")
    name = Column(String(255), nullable=False)
    description = Column(Text)
    agent_spec_json = Column(JSONB)  # Full agent specification (semantic bindings, execution strategy, etc.)
    workflow_definition = Column(JSONB, nullable=False)
    status = Column(Enum(AgentStatus, name='agent_status_enum'), nullable=False, default=AgentStatus.draft)
    version = Column(Integer, default=1)
    mcp_memory_id = Column(Text)  # MCP memory identifier for cross-session learning
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    workspace = relationship("Workspace", back_populates="agents")
    builder = relationship("Builder")
    creator = relationship("User", back_populates="created_agents")
    executions = relationship("AgentExecution", back_populates="agent", cascade="all, delete-orphan")
    agent_versions = relationship("AgentVersion", back_populates="agent", cascade="all, delete-orphan")
    safety_flags = relationship("SafetyFlag", back_populates="agent", cascade="all, delete-orphan")


class AgentVersion(Base):
    """Immutable agent version snapshots."""
    __tablename__ = "agent_versions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    agent_id = Column(UUID(as_uuid=True), ForeignKey("agents.id", ondelete="CASCADE"), nullable=False)
    version_number = Column(Integer, nullable=False)
    spec_snapshot_json = Column(JSONB, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    agent = relationship("Agent", back_populates="agent_versions")

    __table_args__ = (
        Index('ix_agent_version_unique', 'agent_id', 'version_number', unique=True),
    )


class AgentExecution(Base):
    """Agent execution history with full telemetry."""
    __tablename__ = "agent_executions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    workspace_id = Column(UUID(as_uuid=True), ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False)
    agent_id = Column(UUID(as_uuid=True), ForeignKey("agents.id", ondelete="CASCADE"), nullable=False)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    status = Column(Enum(ExecutionStatus, name='execution_status_enum'), nullable=False, default=ExecutionStatus.pending)
    input_instruction = Column(Text)
    execution_summary = Column(Text)
    retry_count = Column(Integer, default=0)
    execution_time_ms = Column(Integer)
    row_count = Column(Integer)
    token_usage = Column(Integer, default=0)
    execution_log = Column(JSONB)
    error_message = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    completed_at = Column(DateTime(timezone=True))

    # Relationships
    workspace = relationship("Workspace", back_populates="executions")
    agent = relationship("Agent", back_populates="executions")
    user = relationship("User", back_populates="executions")

    __table_args__ = (
        Index('ix_agent_executions_workspace_created', 'workspace_id', 'created_at'),
    )


class AgentSession(Base):
    """Conversational agent creation/refinement sessions."""
    __tablename__ = "agent_sessions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    workspace_id = Column(UUID(as_uuid=True), ForeignKey("workspaces.id"
, ondelete="CASCADE"), nullable=False)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    agent_id = Column(UUID(as_uuid=True), ForeignKey("agents.id", ondelete="CASCADE"))

    # Session state (now using enums for consistency)
    status = Column(Enum(SessionStatus, name='session_status_enum'), nullable=False, default=SessionStatus.active)
    session_type = Column(Enum(SessionType, name='session_type_enum'), nullable=False)

    # Conversational context
    context = Column(JSONB, nullable=False, server_default='{}')

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    completed_at = Column(DateTime(timezone=True))

    # Relationships
    workspace = relationship("Workspace", back_populates="sessions")
    user = relationship("User", back_populates="sessions")


# ============================================================
# 6. SCHEMA INTELLIGENCE LAYER (Critical)
# ============================================================

class WorkspaceDataSource(Base):
    """Workspace database connection sources."""
    __tablename__ = "workspace_data_sources"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    workspace_id = Column(UUID(as_uuid=True), ForeignKey("workspaces.id"
, ondelete="CASCADE"), nullable=False)
    type = Column(Enum(DataSourceType, name='data_source_type_enum'), nullable=False)
    name = Column(String(255), nullable=False)
    connection_config_encrypted = Column(JSONB, nullable=False)
    status = Column(String(50), default="active")  # active, inactive, error
    last_scan_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    workspace = relationship("Workspace", back_populates="data_sources")
    snapshots = relationship("SchemaSnapshot", back_populates="data_source", cascade="all, delete-orphan")


class SchemaSnapshot(Base):
    """Versioned snapshots of workspace database schemas."""
    __tablename__ = "schema_snapshots"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    workspace_id = Column(UUID(as_uuid=True), ForeignKey("workspaces.id"
, ondelete="CASCADE"), nullable=False)
    data_source_id = Column(UUID(as_uuid=True), ForeignKey("workspace_data_sources.id", ondelete="CASCADE"), nullable=False)
    raw_schema_json = Column(JSONB, nullable=False)
    compressed_schema_json = Column(JSONB)  # Token-optimized version
    scan_version = Column(Integer, nullable=False, default=1)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    workspace = relationship("Workspace", back_populates="schema_snapshots")
    data_source = relationship("WorkspaceDataSource", back_populates="snapshots")
    entities = relationship("SchemaEntity", back_populates="snapshot", cascade="all, delete-orphan")
    relationships = relationship("SchemaRelationship", back_populates="snapshot", cascade="all, delete-orphan")


class SchemaEntity(Base):
    """
    Semantic entity representation of a database table.
    Maps raw table names to canonical business roles with confidence scores.
    """
    __tablename__ = "schema_entities"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    workspace_id = Column(UUID(as_uuid=True), ForeignKey("workspaces.id"
, ondelete="CASCADE"), nullable=False)
    snapshot_id = Column(UUID(as_uuid=True), ForeignKey("schema_snapshots.id", ondelete="CASCADE"), nullable=False)
    entity_name = Column(String(255), nullable=False)  # Raw table name
    canonical_role = Column(String(100))  # invoice, customer, order, product, etc.
    semantic_label = Column(String(255))  # Human-readable label
    confidence_score = Column(Float, default=0.0)
    metadata_json = Column(JSONB, server_default='{}')
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    snapshot = relationship("SchemaSnapshot", back_populates="entities")
    attributes = relationship("SchemaAttribute", back_populates="entity", cascade="all, delete-orphan")

    __table_args__ = (
        Index('ix_schema_entities_workspace_snapshot', 'workspace_id', 'snapshot_id'),
    )


class SchemaAttribute(Base):
    """
    Semantic attribute (column) representation.
    Maps raw column names to semantic labels with confidence.
    """
    __tablename__ = "schema_attributes"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    entity_id = Column(UUID(as_uuid=True), ForeignKey("schema_entities.id", ondelete="CASCADE"), nullable=False)
    column_name = Column(String(255), nullable=False)
    data_type = Column(String(100), nullable=False)
    semantic_label = Column(String(255))  # Human-readable meaning
    data_role = Column(String(50))  # identifier, measure, dimension, timestamp, etc.
    confidence_score = Column(Float, default=0.0)
    is_primary_key = Column(Boolean, default=False)
    is_nullable = Column(Boolean, default=True)
    metadata_json = Column(JSONB, server_default='{}')

    # Relationships
    entity = relationship("SchemaEntity", back_populates="attributes")


class SchemaRelationship(Base):
    """
    Inferred or explicit relationships between entities.
    Supports both FK-based and heuristic inference.
    """
    __tablename__ = "schema_relationships"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    snapshot_id = Column(UUID(as_uuid=True), ForeignKey("schema_snapshots.id", ondelete="CASCADE"), nullable=False)
    source_entity_id = Column(UUID(as_uuid=True), ForeignKey("schema_entities.id", ondelete="CASCADE"), nullable=False)
    target_entity_id = Column(UUID(as_uuid=True), ForeignKey("schema_entities.id", ondelete="CASCADE"), nullable=False)
    source_column = Column(String(255))
    target_column = Column(String(255))
    relationship_type = Column(Enum(RelationshipType, name='relationship_type_enum'), nullable=False)
    confidence_score = Column(Float, default=0.0)
    is_inferred = Column(Boolean, default=False)
    inference_method = Column(String(100))  # fk_constraint, name_similarity, value_overlap, etc.
    usage_count = Column(Integer, default=0)  # For relationship reinforcement learning
    last_used_at = Column(DateTime(timezone=True))  # Last time this relationship was used in a query
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    snapshot = relationship("SchemaSnapshot", back_populates="relationships")
    source_entity = relationship("SchemaEntity", foreign_keys=[source_entity_id])
    target_entity = relationship("SchemaEntity", foreign_keys=[target_entity_id])


class SchemaOverride(Base):
    """
    Manual workspace corrections to inferred schema intelligence.
    Admin can override entity labels, relationships, and confidence.
    """
    __tablename__ = "schema_overrides"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    workspace_id = Column(UUID(as_uuid=True), ForeignKey("workspaces.id"
, ondelete="CASCADE"), nullable=False)
    entity_or_attribute_id = Column(UUID(as_uuid=True), nullable=False)
    override_type = Column(String(50), nullable=False)  # entity_label, attribute_label, relationship, etc.
    override_definition_json = Column(JSONB, nullable=False)
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class WorkspaceSchemaVersion(Base):
    """Schema upload version history."""
    __tablename__ = "workspace_schema_versions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    workspace_id = Column(UUID(as_uuid=True), ForeignKey("workspaces.id"
, ondelete="CASCADE"), nullable=False)
    version = Column(Integer, nullable=False)
    schema_metadata = Column(JSONB, nullable=False)

    # Upload info
    uploaded_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    upload_source = Column(String(255))  # csv, api, manual, introspection

    # Validation
    validation_status = Column(String(50), nullable=False, default="pending")
    validation_errors = Column(JSONB)

    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    is_active = Column(Boolean, nullable=False, default=True)

    # Relationships
    workspace = relationship("Workspace", back_populates="schema_versions")


# ============================================================
# 7. EXECUTION & RUNTIME LAYER
# ============================================================

class ExecutionPlan(Base):
    """Generated execution plans from builders (validated before execution)."""
    __tablename__ = "execution_plans"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    agent_id = Column(UUID(as_uuid=True), ForeignKey("agents.id", ondelete="CASCADE"), nullable=False)
    plan_json = Column(JSONB, nullable=False)
    validated = Column(Boolean, default=False)
    validation_score = Column(Float)
    validation_details = Column(JSONB)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    agent = relationship("Agent")
    steps = relationship("ExecutionStep", back_populates="plan", cascade="all, delete-orphan")


class ExecutionStep(Base):
    """Individual steps within an execution plan."""
    __tablename__ = "execution_steps"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    execution_plan_id = Column(UUID(as_uuid=True), ForeignKey("execution_plans.id", ondelete="CASCADE"), nullable=False)
    step_type = Column(String(50), nullable=False)  # query, api, analysis, transformation
    step_payload = Column(JSONB, nullable=False)
    order_index = Column(Integer, nullable=False, default=0)
    status = Column(String(50), default="pending")
    result = Column(JSONB)

    # Relationships
    plan = relationship("ExecutionPlan", back_populates="steps")


class QueryCache(Base):
    """Performance optimization: cached query results."""
    __tablename__ = "query_cache"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    workspace_id = Column(UUID(as_uuid=True), ForeignKey("workspaces.id"
, ondelete="CASCADE"), nullable=False)
    query_hash = Column(String(64), nullable=False, index=True)
    query_text = Column(Text, nullable=False)
    result_snapshot = Column(JSONB)
    hit_count = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    expires_at = Column(DateTime(timezone=True), nullable=False)

    __table_args__ = (
        Index('ix_query_cache_workspace_hash', 'workspace_id', 'query_hash'),
    )


# ============================================================
# 8. VALIDATOR & GOVERNANCE LAYER
# ============================================================

class InstructionValidation(Base):
    """
    Records validation results for user instructions.
    Implements the scoring matrix from the plan.
    """
    __tablename__ = "instruction_validations"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    workspace_id = Column(UUID(as_uuid=True), ForeignKey("workspaces.id"
, ondelete="CASCADE"), nullable=False)
    instruction_text = Column(Text, nullable=False)
    intent_type = Column(String(50))  # report, analysis, domain
    confidence_score = Column(Float, default=0.0)
    clarification_required = Column(Boolean, default=False)
    missing_info = Column(JSONB, server_default='[]')
    risk_flags_json = Column(JSONB, server_default='[]')
    recommended_builder = Column(String(50))
    scoring_breakdown = Column(JSONB)  # Detailed scoring per dimension
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (
        Index('ix_instruction_validations_workspace', 'workspace_id', 'created_at'),
    )


class SafetyFlag(Base):
    """Safety flags raised during agent creation or execution."""
    __tablename__ = "safety_flags"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    agent_id = Column(UUID(as_uuid=True), ForeignKey("agents.id", ondelete="CASCADE"), nullable=False)
    flag_type = Column(String(100), nullable=False)  # schema_hallucination, cross_workspace, injection_risk, etc.
    description = Column(Text)
    severity = Column(Enum(SeverityLevel, name='severity_level_enum'), nullable=False, default=SeverityLevel.medium)
    resolved = Column(Boolean, default=False)
    resolved_by = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    resolved_at = Column(DateTime(timezone=True))

    # Relationships
    agent = relationship("Agent", back_populates="safety_flags")


# ============================================================
# 9. OBSERVABILITY & AUDIT
# ============================================================

class PromptLog(Base):
    """Tracks all LLM prompt interactions for observability."""
    __tablename__ = "prompt_logs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    workspace_id = Column(UUID(as_uuid=True), ForeignKey("workspaces.id"
, ondelete="SET NULL"))
    agent_id = Column(UUID(as_uuid=True), ForeignKey("agents.id", ondelete="SET NULL"))
    builder_type = Column(String(50))
    prompt_input = Column(Text, nullable=False)
    prompt_output = Column(Text)
    model_name = Column(String(100))
    token_count_input = Column(Integer, default=0)
    token_count_output = Column(Integer, default=0)
    latency_ms = Column(Integer)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (
        Index('ix_prompt_logs_workspace_created', 'workspace_id', 'created_at'),
    )


class AuditLog(Base):
    """Immutable audit trail for all system actions."""
    __tablename__ = "audit_logs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    workspace_id = Column(UUID(as_uuid=True), ForeignKey("workspaces.id"
, ondelete="SET NULL"))
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"))
    action = Column(String(100), nullable=False)
    resource_type = Column(String(50), nullable=False)
    resource_id = Column(UUID(as_uuid=True))
    details = Column(JSONB)
    ip_address = Column(INET)
    user_agent = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (
        Index('ix_audit_logs_workspace_created', 'workspace_id', 'created_at'),
    )


# ============================================================
# 10. EMBEDDING & INTEGRATION
# ============================================================

class ApiKey(Base):
    """API keys for external integrations (B2B embedding)."""
    __tablename__ = "api_keys"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    workspace_id = Column(UUID(as_uuid=True), ForeignKey("workspaces.id"
, ondelete="CASCADE"), nullable=False)
    key_hash = Column(String(255), nullable=False, unique=True)
    name = Column(String(255), nullable=False)
    scope = Column(JSONB, server_default='[]')  # List of allowed scopes
    is_active = Column(Boolean, default=True)
    last_used_at = Column(DateTime(timezone=True))
    expires_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    workspace = relationship("Workspace", back_populates="api_keys")


# ============================================================
# ExternalIntegration table removed (was unused)
# Purpose: Generic external integrations (Slack, Teams, SSO, etc.)
# Current Reality: Webhooks table handles event-driven integrations
# Future: If needed, Webhooks can be extended or this can be re-added
# ============================================================


class Webhook(Base):
    """
    Webhook configuration for event-driven integrations.
    Supports agent.created, execution.completed, schema.updated events.
    """
    __tablename__ = "webhooks"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    workspace_id = Column(UUID(as_uuid=True), ForeignKey("workspaces.id"
, ondelete="CASCADE"), nullable=False)
    event_type = Column(String(50), nullable=False)  # agent.created, execution.completed, etc.
    url = Column(Text, nullable=False)
    secret = Column(Text, nullable=False)  # For HMAC signature verification
    is_active = Column(Boolean, default=True)
    retry_count = Column(Integer, default=3)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (
        Index('ix_webhooks_workspace', 'workspace_id'),
    )


class UsageMetric(Base):
    """
    Usage tracking for billing and quota enforcement.
    Tracks executions, LLM tokens, storage, and API calls.
    """
    __tablename__ = "usage_metrics"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    workspace_id = Column(UUID(as_uuid=True), ForeignKey("workspaces.id"
, ondelete="CASCADE"), nullable=False)
    metric_type = Column(String(50), nullable=False)  # executions, llm_tokens, storage_gb, api_calls
    value = Column(DECIMAL, nullable=False)
    period_start = Column(DateTime(timezone=True), nullable=False)
    period_end = Column(DateTime(timezone=True), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (
        Index('ix_usage_metrics_workspace_period', 'workspace_id', 'period_start'),
    )


class FeatureFlag(Base):
    """
    Feature flags per workspace for tiered pricing and feature toggling.
    Enables gradual rollout and A/B testing.
    """
    __tablename__ = "feature_flags"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    workspace_id = Column(UUID(as_uuid=True), ForeignKey("workspaces.id"
, ondelete="CASCADE"), nullable=False)
    feature_key = Column(String(100), nullable=False)
    is_enabled = Column(Boolean, default=False)
    config = Column(JSONB, server_default='{}')  # Feature-specific configuration
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (
        Index('ix_feature_flags_workspace_key', 'workspace_id', 'feature_key', unique=True),
    )

class ConsumerApiKeyMapping(Base):
    """
    Maps API keys to specific agents for B2B embedding use cases.
    Allows fine-grained access control and usage tracking per agent.
    """
    __tablename__ = "consumer_api_key_mapping"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    api_key_id = Column(UUID(as_uuid=True), ForeignKey("api_keys.id", ondelete="CASCADE"), nullable=False)
    agent_id = Column(UUID(as_uuid=True), ForeignKey("agents.id", ondelete="CASCADE"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    api_key = relationship("ApiKey")
    agent = relationship("Agent")

# Menu models moved inline to avoid circular imports
# MenuCategory, MenuItem, RoleMenuItemMapping, WorkspaceMenuConfig are now defined in this file


# Menu models added inline


class MenuCategory(Base):
    """
    Top-level menu categories (Home, Studio, Developer, Administration, Profile).
    These are system-level categories that can be customized per workspace.
    """
    __tablename__ = "menu_categories"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(50), nullable=False)  # 'home', 'studio', 'developer', 'administration', 'profile'
    display_name = Column(String(100), nullable=False)  # 'Home', 'Studio', 'Developer', etc.
    icon = Column(String(50), nullable=True)  # Icon name for frontend
    sort_order = Column(Integer, nullable=False, default=0)
    is_system_category = Column(Boolean, default=True)  # True for system categories
    is_active = Column(Boolean, default=True)

    # Workspace association (for custom categories or overrides)
    workspace_id = Column(UUID(as_uuid=True), ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    menu_items = relationship("MenuItem", back_populates="category", cascade="all, delete-orphan")
    workspace = relationship("Workspace")


class MenuItem(Base):
    """
    Individual menu items that belong to categories.
    Can be nested (parent-child relationships) for complex menu structures.
    """
    __tablename__ = "menu_items"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    category_id = Column(UUID(as_uuid=True), ForeignKey("menu_categories.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(100), nullable=False)  # 'view_dashboard', 'view_agents', etc.
    display_name = Column(String(100), nullable=False)  # 'Dashboard', 'Agents', etc.
    url_pattern = Column(Text, nullable=True)  # '/api/v1/dashboard', '/api/v1/agents', etc.
    route = Column(Text, nullable=True)  # '/dashboard', '/agents', etc.
    icon = Column(String(50), nullable=True)  # Icon name for frontend
    sort_order = Column(Integer, nullable=False, default=0)
    is_menu_item = Column(Boolean, default=True)  # Whether this item appears in navigation
    is_active = Column(Boolean, default=True)

    # Parent-child relationship for nested menus
    parent_id = Column(UUID(as_uuid=True), ForeignKey("menu_items.id", ondelete="CASCADE"), nullable=True)

    # Permission association (links to MasterPermissionMenu)
    permission_id = Column(UUID(as_uuid=True), ForeignKey("master_permission_menu.id", ondelete="CASCADE"), nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    category = relationship("MenuCategory", back_populates="menu_items")
    parent = relationship("MenuItem", remote_side=[id], backref="children")
    permission = relationship("MasterPermissionMenu")
    role_mappings = relationship("RoleMenuItemMapping", back_populates="menu_item", cascade="all, delete-orphan")


class RoleMenuItemMapping(Base):
    """
    Maps workspace roles to menu items for fine-grained menu visibility control.
    """
    __tablename__ = "role_menu_item_mapping"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    workspace_role_id = Column(UUID(as_uuid=True), ForeignKey("workspace_roles.id", ondelete="CASCADE"), nullable=False)
    menu_item_id = Column(UUID(as_uuid=True), ForeignKey("menu_items.id", ondelete="CASCADE"), nullable=False)
    is_visible = Column(Boolean, default=True)  # Whether this menu item is visible to the role
    is_enabled = Column(Boolean, default=True)  # Whether this menu item is enabled for the role

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    workspace_role = relationship("WorkspaceRole")
    menu_item = relationship("MenuItem", back_populates="role_mappings")

    __table_args__ = (
        # Ensure unique mapping per role + menu item
        # Index('ix_role_menu_item_unique', 'workspace_role_id', 'menu_item_id', unique=True),
    )


class WorkspaceMenuConfig(Base):
    """
    Workspace-specific menu configuration and overrides.
    Allows workspaces to customize their menu structure.
    """
    __tablename__ = "workspace_menu_config"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    workspace_id = Column(UUID(as_uuid=True), ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False)
    config_type = Column(String(50), nullable=False)  # 'category_order', 'item_visibility', 'custom_items'
    config_data = Column(Text, nullable=False)  # JSON configuration
    is_active = Column(Boolean, default=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    workspace = relationship("Workspace")

    __table_args__ = (
        Index('ix_workspace_menu_config_workspace', 'workspace_id', 'config_type'),
    )
