"""
SQLAlchemy models for AI Platform
Maps to PostgreSQL tables with RLS

Enterprise B2B Multi-Tenant AI Agent Workflow Platform
Aligned with Architecture Blueprint:
- B2B2B multi-tenancy (parent_tenant_id)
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
from database import Base
import uuid
import enum


# ============================================================
# ENUMS
# ============================================================

class TenantStatus(str, enum.Enum):
    active = "active"
    suspended = "suspended"
    inactive = "inactive"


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
    └── consumer_admin (client role) - App integrators (e.g., ICAP)
        └── tenant_admin (client role) - Businesses/organizations
            └── tenant_user (client role) - Employees

    Legacy roles kept for migration:
    - tenant_analyst, tenant_viewer (will be migrated to tenant_user)
    """
    platform_admin = "platform_admin"
    consumer_admin = "consumer_admin"  # NEW: Was tenant_admin
    tenant_admin = "tenant_admin"      # REDEFINED: Was tenant_user
    tenant_user = "tenant_user"        # NEW: Bottom level
    # Legacy (to be removed after migration)
    tenant_analyst = "tenant_analyst"
    tenant_viewer = "tenant_viewer"
    custom = "custom"


class BuilderType(str, enum.Enum):
    report = "report"
    analyst = "analyst"
    domain = "domain"


class DataSourceType(str, enum.Enum):
    postgresql = "postgresql"
    mysql = "mysql"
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
    ACTIVE = "active"
    COMPLETED = "completed"
    ABANDONED = "abandoned"


class SessionType(str, enum.Enum):
    CREATION = "creation"
    REFINEMENT = "refinement"
    EXECUTION = "execution"


class SeverityLevel(str, enum.Enum):
    critical = "critical"
    high = "high"
    medium = "medium"
    low = "low"
    info = "info"


# ============================================================
# 0. ROLE & PERMISSION SYSTEM (UUID-Based)
# ============================================================

class MasterRole(Base):
    """
    Master role table with UUID primary keys.

    Contains:
    - 4 system roles (platform_admin, consumer_admin, tenant_admin, tenant_user)
    - Custom roles created by admins per tenant

    Replaces enum-based roles with database records for extensibility.
    """
    __tablename__ = "master_roles"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(100), unique=True, nullable=False)  # Unique role name
    display_name = Column(String(100), nullable=False)  # User-friendly name
    description = Column(Text)
    keycloak_role_name = Column(String(100), unique=True, nullable=False)  # Maps to Keycloak
    is_system_role = Column(Boolean, default=False)  # TRUE for 4 default roles
    hierarchy_level = Column(Integer, nullable=False)  # 1=platform_admin, 2=consumer_admin, 3=tenant_admin, 4=tenant_user

    # For custom roles: which tenant owns this role
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id", ondelete="CASCADE"))

    # Who created this custom role (for audit)
    created_by_user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"))

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    users = relationship("User", back_populates="master_role", foreign_keys="User.role_id")
    workspace_roles = relationship("WorkspaceRole", back_populates="master_role")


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
    sort_order = Column(Integer, default=0)  # Menu display order

    # For nested menus
    parent_menu_id = Column(UUID(as_uuid=True), ForeignKey("master_permission_menu.id", ondelete="CASCADE"))

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    roles = relationship("RolePermissionMenuMapping", back_populates="permission", cascade="all, delete-orphan")
    parent_menu = relationship("MasterPermissionMenu", remote_side=[id], backref="sub_menus")


class WorkspaceRole(Base):
    """
    Workspace-scoped role instances for multi-tenant isolation.

    Architecture:
    - System roles: References master_roles with custom_role_name = NULL
    - Custom roles: References base master_role + custom_role_name + extra permissions

    Each workspace (tenant) has:
    - 4 system role instances (referencing the 4 master_roles)
    - N custom roles created by admins

    This ensures perfect multi-tenant isolation:
    - Custom roles in Workspace A are invisible to Workspace B
    """
    __tablename__ = "workspace_roles"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False)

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
    tenant = relationship("Tenant", back_populates="workspace_roles")
    master_role = relationship("MasterRole", back_populates="workspace_roles")
    users = relationship("User", back_populates="workspace_role", foreign_keys="User.workspace_role_id")
    permissions = relationship("RolePermissionMenuMapping", back_populates="workspace_role", cascade="all, delete-orphan")

    __table_args__ = (
        Index('ix_workspace_roles_tenant', 'tenant_id'),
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

class Tenant(Base):
    """
    B2B Tenant model with hierarchical support.

    Supports:
    - Platform tenant (top level)
    - Application owner tenant (B2B customer)
    - Sub-tenant hierarchy (B2B2B - customer's customer)
    """
    __tablename__ = "tenants"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    slug = Column(String(100), unique=True, nullable=False)
    status = Column(Enum(TenantStatus, name='tenant_status_enum'), nullable=False, default=TenantStatus.active)
    plan_type = Column(String(50), default="standard")  # free, standard, enterprise

    # B2B2B hierarchy: parent_tenant_id enables nested tenancy
    parent_tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id", ondelete="SET NULL"), nullable=True)

    # Consumer relationship: which consumer_admin owns this tenant
    consumer_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)

    # Database connection (optional - set when tenant connects their DB)
    db_type = Column(Enum(DBType, name='db_type_enum'), nullable=True)
    db_config = Column(JSONB, nullable=True)  # Encrypted connection config

    # Schema state
    schema_metadata = Column(JSONB)
    schema_version = Column(Integer, default=1)

    # Settings
    settings = Column(JSONB, server_default='{}')  # Tenant-level config
    mcp_config = Column(JSONB, server_default='{}')  # MCP integration configuration

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    parent_tenant = relationship("Tenant", remote_side=[id], backref="sub_tenants")
    consumer = relationship("User", foreign_keys=[consumer_id], post_update=True)  # The consumer_admin who owns this tenant
    users = relationship("User", foreign_keys="[User.tenant_id]", back_populates="tenant", cascade="all, delete-orphan", overlaps="consumer")
    workspace_roles = relationship("WorkspaceRole", back_populates="tenant", cascade="all, delete-orphan")
    agents = relationship("Agent", back_populates="tenant", cascade="all, delete-orphan")
    executions = relationship("AgentExecution", back_populates="tenant", cascade="all, delete-orphan")
    sessions = relationship("AgentSession", back_populates="tenant", cascade="all, delete-orphan")
    schema_versions = relationship("TenantSchemaVersion", back_populates="tenant", cascade="all, delete-orphan")
    data_sources = relationship("TenantDataSource", back_populates="tenant", cascade="all, delete-orphan")
    schema_snapshots = relationship("SchemaSnapshot", back_populates="tenant", cascade="all, delete-orphan")
    template_clones = relationship("TenantTemplateClone", back_populates="tenant", cascade="all, delete-orphan")
    policy_rules = relationship("PolicyRule", back_populates="tenant", cascade="all, delete-orphan")
    api_keys = relationship("ApiKey", back_populates="tenant", cascade="all, delete-orphan")
    webhooks = relationship("Webhook", cascade="all, delete-orphan")
    usage_metrics = relationship("UsageMetric", cascade="all, delete-orphan")
    feature_flags = relationship("FeatureFlag", cascade="all, delete-orphan")


class User(Base):
    """
    Application user with Keycloak identity mapping.

    Role Architecture (Workspace-Based):
    - PRIMARY: workspace_role_id → workspace_roles (per-tenant role instance)
    - LEGACY: role_id → master_roles (kept for backward compatibility)

    tenant_id is nullable for platform_admin users who don't belong to any tenant.
    All other users (consumer_admin, tenant_admin, tenant_user) must have a tenant.
    """
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id", ondelete="CASCADE"), nullable=True)  # NULL for platform_admin
    keycloak_id = Column(UUID(as_uuid=True), unique=True, nullable=False)
    email = Column(String(255), nullable=False)
    name = Column(String(255))

    # PRIMARY: Workspace-based role system (post-migration)
    workspace_role_id = Column(UUID(as_uuid=True), ForeignKey("workspace_roles.id", ondelete="RESTRICT"), nullable=False)

    # LEGACY: Direct master_role reference (deprecated after workspace migration)
    role_id = Column(UUID(as_uuid=True), ForeignKey("master_roles.id", ondelete="RESTRICT"), nullable=True)

    # LEGACY: Enum-based role (will be removed in future)
    role = Column(Enum(UserRole, name='user_role_enum'))

    # Hierarchy tracking: who created/invited this user
    created_by_user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    tenant = relationship("Tenant", foreign_keys=[tenant_id], back_populates="users", overlaps="consumer")
    workspace_role = relationship("WorkspaceRole", back_populates="users", foreign_keys=[workspace_role_id])
    master_role = relationship("MasterRole", back_populates="users", foreign_keys=[role_id])
    created_agents = relationship("Agent", back_populates="creator")
    executions = relationship("AgentExecution", back_populates="user")
    sessions = relationship("AgentSession", back_populates="user")
    memberships = relationship("TenantMembership", back_populates="user", cascade="all, delete-orphan")


class TenantMembership(Base):
    """
    Tracks user membership across tenants.
    Supports users belonging to multiple tenants with different roles.

    NOTE: Currently unused in the application. Users have direct tenant_id assignment.
    Consider removing if multi-tenant membership is not needed.
    """
    __tablename__ = "tenant_memberships"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False)
    workspace_role_id = Column(UUID(as_uuid=True), ForeignKey("workspace_roles.id", ondelete="SET NULL"))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    user = relationship("User", back_populates="memberships")
    tenant = relationship("Tenant")
    workspace_role = relationship("WorkspaceRole")

    __table_args__ = (
        Index('ix_tenant_memberships_user_tenant', 'user_id', 'tenant_id', unique=True),
    )


# ============================================================
# 2. AUTHORIZATION & POLICY LAYER
# ============================================================
# LEGACY TABLES REMOVED: Role, Permission, RolePermission
# Use WorkspaceRole, MasterPermissionMenu, RolePermissionMenuMapping instead
# ============================================================

class PolicyRule(Base):
    """
    Controls which builders, templates, and domains are allowed per tenant.
    Supports fine-grained access control.
    """
    __tablename__ = "policy_rules"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False)
    scope = Column(String(50), nullable=False)  # 'builder', 'template', 'agent', 'domain'
    resource_id = Column(UUID(as_uuid=True))
    condition_json = Column(JSONB, server_default='{}')
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    tenant = relationship("Tenant", back_populates="policy_rules")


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
    clones = relationship("TenantTemplateClone", back_populates="template")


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


class TenantTemplateClone(Base):
    """
    When a tenant clones a template for customization.
    Links template to the agent created from it.
    """
    __tablename__ = "tenant_template_clones"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False)
    template_id = Column(UUID(as_uuid=True), ForeignKey("templates.id", ondelete="CASCADE"), nullable=False)
    customized_definition_json = Column(JSONB)
    created_agent_id = Column(UUID(as_uuid=True), ForeignKey("agents.id", ondelete="SET NULL"))
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    tenant = relationship("Tenant", back_populates="template_clones")
    template = relationship("Template", back_populates="clones")
    agent = relationship("Agent")


# ============================================================
# 5. AGENT LIFECYCLE LAYER
# ============================================================

class Agent(Base):
    """AI agent workflow with full lifecycle tracking."""
    __tablename__ = "agents"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False)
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
    tenant = relationship("Tenant", back_populates="agents")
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
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False)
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
    tenant = relationship("Tenant", back_populates="executions")
    agent = relationship("Agent", back_populates="executions")
    user = relationship("User", back_populates="executions")

    __table_args__ = (
        Index('ix_agent_executions_tenant_created', 'tenant_id', 'created_at'),
    )


class AgentSession(Base):
    """Conversational agent creation/refinement sessions."""
    __tablename__ = "agent_sessions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    agent_id = Column(UUID(as_uuid=True), ForeignKey("agents.id", ondelete="CASCADE"))

    # Session state
    status = Column(String(50), nullable=False, default="active")
    session_type = Column(String(50), nullable=False)

    # Conversational context
    context = Column(JSONB, nullable=False, server_default='{}')

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    completed_at = Column(DateTime(timezone=True))

    # Relationships
    tenant = relationship("Tenant", back_populates="sessions")
    user = relationship("User", back_populates="sessions")


# ============================================================
# 6. SCHEMA INTELLIGENCE LAYER (Critical)
# ============================================================

class TenantDataSource(Base):
    """Tenant database connection sources."""
    __tablename__ = "tenant_data_sources"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False)
    type = Column(Enum(DataSourceType, name='data_source_type_enum'), nullable=False)
    name = Column(String(255), nullable=False)
    connection_config_encrypted = Column(JSONB, nullable=False)
    status = Column(String(50), default="active")  # active, inactive, error
    last_scan_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    tenant = relationship("Tenant", back_populates="data_sources")
    snapshots = relationship("SchemaSnapshot", back_populates="data_source", cascade="all, delete-orphan")


class SchemaSnapshot(Base):
    """Versioned snapshots of tenant database schemas."""
    __tablename__ = "schema_snapshots"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False)
    data_source_id = Column(UUID(as_uuid=True), ForeignKey("tenant_data_sources.id", ondelete="CASCADE"), nullable=False)
    raw_schema_json = Column(JSONB, nullable=False)
    compressed_schema_json = Column(JSONB)  # Token-optimized version
    scan_version = Column(Integer, nullable=False, default=1)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    tenant = relationship("Tenant", back_populates="schema_snapshots")
    data_source = relationship("TenantDataSource", back_populates="snapshots")
    entities = relationship("SchemaEntity", back_populates="snapshot", cascade="all, delete-orphan")
    relationships = relationship("SchemaRelationship", back_populates="snapshot", cascade="all, delete-orphan")


class SchemaEntity(Base):
    """
    Semantic entity representation of a database table.
    Maps raw table names to canonical business roles with confidence scores.
    """
    __tablename__ = "schema_entities"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False)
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
        Index('ix_schema_entities_tenant_snapshot', 'tenant_id', 'snapshot_id'),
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
    Manual tenant corrections to inferred schema intelligence.
    Admin can override entity labels, relationships, and confidence.
    """
    __tablename__ = "schema_overrides"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False)
    entity_or_attribute_id = Column(UUID(as_uuid=True), nullable=False)
    override_type = Column(String(50), nullable=False)  # entity_label, attribute_label, relationship, etc.
    override_definition_json = Column(JSONB, nullable=False)
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class TenantSchemaVersion(Base):
    """Schema upload version history."""
    __tablename__ = "tenant_schema_versions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False)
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
    tenant = relationship("Tenant", back_populates="schema_versions")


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
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False)
    query_hash = Column(String(64), nullable=False, index=True)
    query_text = Column(Text, nullable=False)
    result_snapshot = Column(JSONB)
    hit_count = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    expires_at = Column(DateTime(timezone=True), nullable=False)

    __table_args__ = (
        Index('ix_query_cache_tenant_hash', 'tenant_id', 'query_hash'),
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
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False)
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
        Index('ix_instruction_validations_tenant', 'tenant_id', 'created_at'),
    )


class SafetyFlag(Base):
    """Safety flags raised during agent creation or execution."""
    __tablename__ = "safety_flags"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    agent_id = Column(UUID(as_uuid=True), ForeignKey("agents.id", ondelete="CASCADE"), nullable=False)
    flag_type = Column(String(100), nullable=False)  # schema_hallucination, cross_tenant, injection_risk, etc.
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
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id", ondelete="SET NULL"))
    agent_id = Column(UUID(as_uuid=True), ForeignKey("agents.id", ondelete="SET NULL"))
    builder_type = Column(String(50))
    prompt_input = Column(Text, nullable=False)
    prompt_output = Column(Text)
    model_name = Column(String(100))
    token_count_input = Column(Integer, default=0)
    token_count_output = Column(Integer, default=0)
    latency_ms = Column(Integer)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (
        Index('ix_prompt_logs_tenant_created', 'tenant_id', 'created_at'),
    )


class AuditLog(Base):
    """Immutable audit trail for all system actions."""
    __tablename__ = "audit_logs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id", ondelete="SET NULL"))
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"))
    action = Column(String(100), nullable=False)
    resource_type = Column(String(50), nullable=False)
    resource_id = Column(UUID(as_uuid=True))
    details = Column(JSONB)
    ip_address = Column(INET)
    user_agent = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (
        Index('ix_audit_logs_tenant_created', 'tenant_id', 'created_at'),
    )


# ============================================================
# 10. EMBEDDING & INTEGRATION
# ============================================================

class ApiKey(Base):
    """API keys for external integrations (B2B embedding)."""
    __tablename__ = "api_keys"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False)
    key_hash = Column(String(255), nullable=False, unique=True)
    name = Column(String(255), nullable=False)
    scope = Column(JSONB, server_default='[]')  # List of allowed scopes
    is_active = Column(Boolean, default=True)
    last_used_at = Column(DateTime(timezone=True))
    expires_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    tenant = relationship("Tenant", back_populates="api_keys")


class ExternalIntegration(Base):
    """External service integrations per tenant (webhooks, SSO, etc.)."""
    __tablename__ = "external_integrations"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False)
    provider = Column(String(100), nullable=False)  # webhook, slack, teams, etc.
    config_json = Column(JSONB, nullable=False)
    status = Column(String(50), default="active")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class Webhook(Base):
    """
    Webhook configuration for event-driven integrations.
    Supports agent.created, execution.completed, schema.updated events.
    """
    __tablename__ = "webhooks"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False)
    event_type = Column(String(50), nullable=False)  # agent.created, execution.completed, etc.
    url = Column(Text, nullable=False)
    secret = Column(Text, nullable=False)  # For HMAC signature verification
    is_active = Column(Boolean, default=True)
    retry_count = Column(Integer, default=3)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (
        Index('ix_webhooks_tenant', 'tenant_id'),
    )


class UsageMetric(Base):
    """
    Usage tracking for billing and quota enforcement.
    Tracks executions, LLM tokens, storage, and API calls.
    """
    __tablename__ = "usage_metrics"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False)
    metric_type = Column(String(50), nullable=False)  # executions, llm_tokens, storage_gb, api_calls
    value = Column(DECIMAL, nullable=False)
    period_start = Column(DateTime(timezone=True), nullable=False)
    period_end = Column(DateTime(timezone=True), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (
        Index('ix_usage_metrics_tenant_period', 'tenant_id', 'period_start'),
    )


class FeatureFlag(Base):
    """
    Feature flags per tenant for tiered pricing and feature toggling.
    Enables gradual rollout and A/B testing.
    """
    __tablename__ = "feature_flags"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False)
    feature_key = Column(String(100), nullable=False)
    is_enabled = Column(Boolean, default=False)
    config = Column(JSONB, server_default='{}')  # Feature-specific configuration
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (
        Index('ix_feature_flags_tenant_key', 'tenant_id', 'feature_key', unique=True),
    )
