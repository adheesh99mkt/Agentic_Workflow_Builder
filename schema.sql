--
-- PostgreSQL database dump
--

\restrict wGS6598aG29UPuoWmQvw5JljTRl3QFrhzxuNgYxoQeHqRFKKvVByeEEY8S2mUnI

-- Dumped from database version 15.15
-- Dumped by pg_dump version 15.15

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

--
-- Name: pgcrypto; Type: EXTENSION; Schema: -; Owner: -
--

CREATE EXTENSION IF NOT EXISTS pgcrypto WITH SCHEMA public;


--
-- Name: EXTENSION pgcrypto; Type: COMMENT; Schema: -; Owner: -
--

COMMENT ON EXTENSION pgcrypto IS 'cryptographic functions';


--
-- Name: uuid-ossp; Type: EXTENSION; Schema: -; Owner: -
--

CREATE EXTENSION IF NOT EXISTS "uuid-ossp" WITH SCHEMA public;


--
-- Name: EXTENSION "uuid-ossp"; Type: COMMENT; Schema: -; Owner: -
--

COMMENT ON EXTENSION "uuid-ossp" IS 'generate universally unique identifiers (UUIDs)';


--
-- Name: agent_status_enum; Type: TYPE; Schema: public; Owner: -
--

CREATE TYPE public.agent_status_enum AS ENUM (
    'draft',
    'active',
    'paused',
    'archived'
);


--
-- Name: agentstatus; Type: TYPE; Schema: public; Owner: -
--

CREATE TYPE public.agentstatus AS ENUM (
    'DRAFT',
    'ACTIVE',
    'PAUSED',
    'ARCHIVED'
);


--
-- Name: builder_type_enum; Type: TYPE; Schema: public; Owner: -
--

CREATE TYPE public.builder_type_enum AS ENUM (
    'report',
    'analyst',
    'domain'
);


--
-- Name: data_source_type_enum; Type: TYPE; Schema: public; Owner: -
--

CREATE TYPE public.data_source_type_enum AS ENUM (
    'postgresql',
    'mysql',
    'csv',
    'api'
);


--
-- Name: db_type_enum; Type: TYPE; Schema: public; Owner: -
--

CREATE TYPE public.db_type_enum AS ENUM (
    'postgresql',
    'mysql',
    'mssql',
    'oracle'
);


--
-- Name: dbtype; Type: TYPE; Schema: public; Owner: -
--

CREATE TYPE public.dbtype AS ENUM (
    'POSTGRESQL',
    'MYSQL',
    'MSSQL',
    'ORACLE'
);


--
-- Name: execution_status_enum; Type: TYPE; Schema: public; Owner: -
--

CREATE TYPE public.execution_status_enum AS ENUM (
    'pending',
    'running',
    'completed',
    'failed',
    'cancelled'
);


--
-- Name: executionstatus; Type: TYPE; Schema: public; Owner: -
--

CREATE TYPE public.executionstatus AS ENUM (
    'PENDING',
    'RUNNING',
    'COMPLETED',
    'FAILED',
    'CANCELLED'
);


--
-- Name: relationship_type_enum; Type: TYPE; Schema: public; Owner: -
--

CREATE TYPE public.relationship_type_enum AS ENUM (
    'one_to_one',
    'one_to_many',
    'many_to_many'
);


--
-- Name: severity_level_enum; Type: TYPE; Schema: public; Owner: -
--

CREATE TYPE public.severity_level_enum AS ENUM (
    'critical',
    'high',
    'medium',
    'low',
    'info'
);


--
-- Name: tenant_status_enum; Type: TYPE; Schema: public; Owner: -
--

CREATE TYPE public.tenant_status_enum AS ENUM (
    'active',
    'suspended',
    'inactive'
);


--
-- Name: tenantstatus; Type: TYPE; Schema: public; Owner: -
--

CREATE TYPE public.tenantstatus AS ENUM (
    'ACTIVE',
    'SUSPENDED',
    'INACTIVE'
);


--
-- Name: user_role_enum; Type: TYPE; Schema: public; Owner: -
--

CREATE TYPE public.user_role_enum AS ENUM (
    'platform_admin',
    'tenant_admin',
    'tenant_user',
    'tenant_analyst',
    'tenant_viewer',
    'custom',
    'consumer_admin'
);


--
-- Name: userrole; Type: TYPE; Schema: public; Owner: -
--

CREATE TYPE public.userrole AS ENUM (
    'PLATFORM_ADMIN',
    'TENANT_ADMIN',
    'TENANT_USER',
    'TENANT_ANALYST',
    'TENANT_VIEWER'
);


--
-- Name: update_updated_at_column(); Type: FUNCTION; Schema: public; Owner: -
--

CREATE FUNCTION public.update_updated_at_column() RETURNS trigger
    LANGUAGE plpgsql
    AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$;


SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: agent_executions; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.agent_executions (
    id uuid DEFAULT public.uuid_generate_v4() NOT NULL,
    tenant_id uuid NOT NULL,
    agent_id uuid NOT NULL,
    user_id uuid NOT NULL,
    status public.execution_status_enum DEFAULT 'pending'::public.execution_status_enum NOT NULL,
    retry_count integer DEFAULT 0,
    execution_time_ms integer,
    row_count integer,
    execution_log jsonb,
    error_message text,
    created_at timestamp with time zone DEFAULT CURRENT_TIMESTAMP,
    completed_at timestamp with time zone,
    execution_summary text,
    input_instruction text,
    token_usage integer
);


--
-- Name: agent_sessions; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.agent_sessions (
    id uuid DEFAULT public.uuid_generate_v4() NOT NULL,
    tenant_id uuid NOT NULL,
    user_id uuid NOT NULL,
    agent_id uuid,
    context jsonb,
    is_active boolean DEFAULT true,
    created_at timestamp with time zone DEFAULT CURRENT_TIMESTAMP,
    updated_at timestamp with time zone DEFAULT CURRENT_TIMESTAMP,
    completed_at timestamp with time zone,
    session_type character varying(50) DEFAULT 'CREATION'::character varying NOT NULL,
    status character varying(50) DEFAULT 'ACTIVE'::character varying NOT NULL
);


--
-- Name: agent_versions; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.agent_versions (
    id uuid NOT NULL,
    agent_id uuid NOT NULL,
    version_number integer NOT NULL,
    spec_snapshot_json jsonb NOT NULL,
    created_at timestamp with time zone DEFAULT now()
);


--
-- Name: agents; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.agents (
    id uuid DEFAULT public.uuid_generate_v4() NOT NULL,
    tenant_id uuid NOT NULL,
    engine_type character varying(50) NOT NULL,
    engine_version character varying(20) DEFAULT '1.0'::character varying NOT NULL,
    name character varying(255) NOT NULL,
    description text,
    workflow_definition jsonb NOT NULL,
    status public.agent_status_enum DEFAULT 'draft'::public.agent_status_enum NOT NULL,
    created_by uuid NOT NULL,
    created_at timestamp with time zone DEFAULT CURRENT_TIMESTAMP,
    updated_at timestamp with time zone DEFAULT CURRENT_TIMESTAMP,
    builder_id uuid,
    template_id uuid,
    agent_spec_json jsonb,
    version integer DEFAULT 1,
    mcp_memory_id text
);


--
-- Name: api_keys; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.api_keys (
    id uuid NOT NULL,
    tenant_id uuid NOT NULL,
    user_id uuid NOT NULL,
    key_hash character varying(255) NOT NULL,
    prefix character varying(20) NOT NULL,
    name character varying(100) NOT NULL,
    created_at timestamp with time zone DEFAULT now(),
    expires_at timestamp with time zone,
    is_active boolean,
    last_used_at timestamp with time zone,
    scope jsonb DEFAULT '[]'::jsonb
);


--
-- Name: audit_logs; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.audit_logs (
    id uuid DEFAULT public.uuid_generate_v4() NOT NULL,
    tenant_id uuid,
    user_id uuid,
    action character varying(100) NOT NULL,
    resource_type character varying(50) NOT NULL,
    resource_id uuid,
    details jsonb,
    ip_address inet,
    user_agent text,
    created_at timestamp with time zone DEFAULT CURRENT_TIMESTAMP
);


--
-- Name: builder_versions; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.builder_versions (
    id uuid NOT NULL,
    builder_id uuid NOT NULL,
    version_number character varying(20) NOT NULL,
    prompt_contract jsonb NOT NULL,
    validator_contract jsonb NOT NULL,
    output_schema jsonb,
    release_notes text,
    is_active boolean,
    created_at timestamp with time zone DEFAULT now()
);


--
-- Name: builders; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.builders (
    id uuid NOT NULL,
    name character varying(100) NOT NULL,
    type public.builder_type_enum NOT NULL,
    version character varying(20) NOT NULL,
    status character varying(50) NOT NULL,
    description text,
    config_json jsonb DEFAULT '{}'::jsonb,
    capabilities jsonb DEFAULT '[]'::jsonb,
    created_at timestamp with time zone DEFAULT now(),
    updated_at timestamp with time zone DEFAULT now()
);


--
-- Name: execution_plans; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.execution_plans (
    id uuid NOT NULL,
    agent_id uuid NOT NULL,
    plan_json jsonb NOT NULL,
    validated boolean,
    validation_score double precision,
    validation_details jsonb,
    created_at timestamp with time zone DEFAULT now()
);


--
-- Name: execution_steps; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.execution_steps (
    id uuid NOT NULL,
    execution_plan_id uuid NOT NULL,
    step_type character varying(50) NOT NULL,
    step_payload jsonb NOT NULL,
    order_index integer NOT NULL,
    status character varying(50),
    result jsonb
);


--
-- Name: external_integrations; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.external_integrations (
    id uuid NOT NULL,
    tenant_id uuid NOT NULL,
    provider character varying(100) NOT NULL,
    config_json jsonb NOT NULL,
    status character varying(50),
    created_at timestamp with time zone DEFAULT now(),
    updated_at timestamp with time zone DEFAULT now()
);


--
-- Name: feature_flags; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.feature_flags (
    id uuid NOT NULL,
    tenant_id uuid NOT NULL,
    feature_key character varying(100) NOT NULL,
    is_enabled boolean,
    config jsonb DEFAULT '{}'::jsonb,
    created_at timestamp with time zone DEFAULT now()
);


--
-- Name: instruction_validations; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.instruction_validations (
    id uuid NOT NULL,
    tenant_id uuid NOT NULL,
    instruction_text text NOT NULL,
    intent_type character varying(50),
    confidence_score double precision,
    clarification_required boolean,
    missing_info jsonb DEFAULT '[]'::jsonb,
    risk_flags_json jsonb DEFAULT '[]'::jsonb,
    recommended_builder character varying(50),
    scoring_breakdown jsonb,
    created_at timestamp with time zone DEFAULT now()
);


--
-- Name: master_permission_menu; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.master_permission_menu (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    name character varying(100) NOT NULL,
    display_name character varying(100) NOT NULL,
    description text,
    menu_category character varying(50),
    url_pattern text NOT NULL,
    http_method character varying(10) DEFAULT 'GET'::character varying,
    is_menu_item boolean DEFAULT false,
    icon character varying(50),
    sort_order integer DEFAULT 0,
    parent_menu_id uuid,
    created_at timestamp with time zone DEFAULT now(),
    updated_at timestamp with time zone DEFAULT now()
);


--
-- Name: master_roles; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.master_roles (
    id uuid NOT NULL,
    name character varying(100) NOT NULL,
    display_name character varying(100) NOT NULL,
    description text,
    keycloak_role_name character varying(100) NOT NULL,
    is_system_role boolean DEFAULT false,
    hierarchy_level integer NOT NULL,
    tenant_id uuid,
    created_by_user_id uuid,
    created_at timestamp with time zone DEFAULT now(),
    updated_at timestamp with time zone DEFAULT now()
);


--
-- Name: permissions; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.permissions (
    id uuid NOT NULL,
    name character varying(100) NOT NULL,
    resource character varying(100) NOT NULL,
    action character varying(50) NOT NULL,
    description text,
    created_at timestamp with time zone DEFAULT now(),
    route character varying(255),
    method character varying(10) DEFAULT 'GET'::character varying,
    is_menu_item boolean DEFAULT false
);


--
-- Name: policy_rules; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.policy_rules (
    id uuid NOT NULL,
    tenant_id uuid NOT NULL,
    scope character varying(50) NOT NULL,
    resource_id uuid,
    condition_json jsonb DEFAULT '{}'::jsonb,
    is_active boolean,
    created_at timestamp with time zone DEFAULT now()
);


--
-- Name: prompt_logs; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.prompt_logs (
    id uuid NOT NULL,
    tenant_id uuid,
    agent_id uuid,
    builder_type character varying(50),
    prompt_input text NOT NULL,
    prompt_output text,
    model_name character varying(100),
    token_count_input integer,
    token_count_output integer,
    latency_ms integer,
    created_at timestamp with time zone DEFAULT now()
);


--
-- Name: query_cache; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.query_cache (
    id uuid NOT NULL,
    tenant_id uuid NOT NULL,
    query_hash character varying(64) NOT NULL,
    query_text text NOT NULL,
    result_snapshot jsonb,
    hit_count integer,
    created_at timestamp with time zone DEFAULT now(),
    expires_at timestamp with time zone NOT NULL
);


--
-- Name: role_permission_menu_mapping; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.role_permission_menu_mapping (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    workspace_role_id uuid NOT NULL,
    permission_id uuid NOT NULL,
    created_at timestamp with time zone DEFAULT now()
);


--
-- Name: role_permissions; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.role_permissions (
    id uuid NOT NULL,
    role_id uuid NOT NULL,
    permission_id uuid NOT NULL
);


--
-- Name: roles; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.roles (
    id uuid NOT NULL,
    tenant_id uuid NOT NULL,
    name character varying(100) NOT NULL,
    description character varying(255),
    permissions jsonb DEFAULT '[]'::jsonb NOT NULL,
    created_at timestamp with time zone DEFAULT now(),
    updated_at timestamp with time zone DEFAULT now(),
    is_system_role boolean DEFAULT false
);


--
-- Name: safety_flags; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.safety_flags (
    id uuid NOT NULL,
    agent_id uuid NOT NULL,
    flag_type character varying(100) NOT NULL,
    description text,
    severity public.severity_level_enum NOT NULL,
    resolved boolean,
    resolved_by uuid,
    created_at timestamp with time zone DEFAULT now(),
    resolved_at timestamp with time zone
);


--
-- Name: schema_attributes; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.schema_attributes (
    id uuid NOT NULL,
    entity_id uuid NOT NULL,
    column_name character varying(255) NOT NULL,
    data_type character varying(100) NOT NULL,
    semantic_label character varying(255),
    data_role character varying(50),
    confidence_score double precision,
    is_primary_key boolean,
    is_nullable boolean,
    metadata_json jsonb DEFAULT '{}'::jsonb
);


--
-- Name: schema_entities; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.schema_entities (
    id uuid NOT NULL,
    tenant_id uuid NOT NULL,
    snapshot_id uuid NOT NULL,
    entity_name character varying(255) NOT NULL,
    canonical_role character varying(100),
    semantic_label character varying(255),
    confidence_score double precision,
    metadata_json jsonb DEFAULT '{}'::jsonb,
    created_at timestamp with time zone DEFAULT now()
);


--
-- Name: schema_overrides; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.schema_overrides (
    id uuid NOT NULL,
    tenant_id uuid NOT NULL,
    entity_or_attribute_id uuid NOT NULL,
    override_type character varying(50) NOT NULL,
    override_definition_json jsonb NOT NULL,
    created_by uuid,
    created_at timestamp with time zone DEFAULT now()
);


--
-- Name: schema_relationships; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.schema_relationships (
    id uuid NOT NULL,
    snapshot_id uuid NOT NULL,
    source_entity_id uuid NOT NULL,
    target_entity_id uuid NOT NULL,
    source_column character varying(255),
    target_column character varying(255),
    relationship_type public.relationship_type_enum NOT NULL,
    confidence_score double precision,
    is_inferred boolean,
    inference_method character varying(100),
    created_at timestamp with time zone DEFAULT now(),
    last_used_at timestamp with time zone,
    usage_count integer
);


--
-- Name: schema_snapshots; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.schema_snapshots (
    id uuid NOT NULL,
    tenant_id uuid NOT NULL,
    data_source_id uuid NOT NULL,
    raw_schema_json jsonb NOT NULL,
    compressed_schema_json jsonb,
    scan_version integer NOT NULL,
    is_active boolean,
    created_at timestamp with time zone DEFAULT now()
);


--
-- Name: template_versions; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.template_versions (
    id uuid NOT NULL,
    template_id uuid NOT NULL,
    version_number character varying(20) NOT NULL,
    definition_json jsonb NOT NULL,
    migration_notes text,
    created_at timestamp with time zone DEFAULT now()
);


--
-- Name: templates; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.templates (
    id uuid NOT NULL,
    name character varying(255) NOT NULL,
    domain character varying(100) NOT NULL,
    category character varying(100) NOT NULL,
    description text,
    intent_json jsonb NOT NULL,
    logic_structure_json jsonb DEFAULT '{}'::jsonb,
    constraints_json jsonb DEFAULT '{}'::jsonb,
    output_format character varying(50),
    version character varying(20),
    is_system_template boolean,
    is_active boolean,
    created_at timestamp with time zone DEFAULT now(),
    updated_at timestamp with time zone DEFAULT now()
);


--
-- Name: tenant_data_sources; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.tenant_data_sources (
    id uuid NOT NULL,
    tenant_id uuid NOT NULL,
    type public.data_source_type_enum NOT NULL,
    name character varying(255) NOT NULL,
    connection_config_encrypted jsonb NOT NULL,
    status character varying(50),
    last_scan_at timestamp with time zone,
    created_at timestamp with time zone DEFAULT now(),
    updated_at timestamp with time zone DEFAULT now()
);


--
-- Name: tenant_memberships; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.tenant_memberships (
    id uuid NOT NULL,
    user_id uuid NOT NULL,
    tenant_id uuid NOT NULL,
    role_id uuid,
    is_active boolean,
    created_at timestamp with time zone DEFAULT now()
);


--
-- Name: tenant_schema_versions; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.tenant_schema_versions (
    id uuid DEFAULT public.uuid_generate_v4() NOT NULL,
    tenant_id uuid NOT NULL,
    version integer NOT NULL,
    schema_metadata jsonb NOT NULL,
    uploaded_by uuid NOT NULL,
    uploaded_at timestamp with time zone DEFAULT CURRENT_TIMESTAMP,
    upload_source character varying(255),
    validation_status character varying(50) DEFAULT 'pending'::character varying NOT NULL,
    validation_errors jsonb,
    created_at timestamp with time zone DEFAULT now(),
    is_active boolean DEFAULT true NOT NULL
);


--
-- Name: tenant_template_clones; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.tenant_template_clones (
    id uuid NOT NULL,
    tenant_id uuid NOT NULL,
    template_id uuid NOT NULL,
    customized_definition_json jsonb,
    created_agent_id uuid,
    created_by uuid,
    created_at timestamp with time zone DEFAULT now()
);


--
-- Name: tenants; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.tenants (
    id uuid DEFAULT public.uuid_generate_v4() NOT NULL,
    name character varying(255) NOT NULL,
    slug character varying(100) NOT NULL,
    status public.tenant_status_enum DEFAULT 'active'::public.tenant_status_enum NOT NULL,
    db_type public.db_type_enum,
    db_config jsonb,
    schema_metadata jsonb,
    schema_version integer DEFAULT 1,
    created_at timestamp with time zone DEFAULT CURRENT_TIMESTAMP,
    updated_at timestamp with time zone DEFAULT CURRENT_TIMESTAMP,
    plan_type character varying(50) DEFAULT 'standard'::character varying,
    parent_tenant_id uuid,
    settings jsonb DEFAULT '{}'::jsonb,
    mcp_config jsonb DEFAULT '{}'::jsonb,
    consumer_id uuid
);


--
-- Name: usage_metrics; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.usage_metrics (
    id uuid NOT NULL,
    tenant_id uuid NOT NULL,
    metric_type character varying(50) NOT NULL,
    value numeric NOT NULL,
    period_start timestamp with time zone NOT NULL,
    period_end timestamp with time zone NOT NULL,
    created_at timestamp with time zone DEFAULT now()
);


--
-- Name: users; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.users (
    id uuid DEFAULT public.uuid_generate_v4() NOT NULL,
    tenant_id uuid,
    keycloak_id uuid NOT NULL,
    email character varying(255) NOT NULL,
    role public.user_role_enum NOT NULL,
    is_active boolean DEFAULT true,
    created_at timestamp with time zone DEFAULT CURRENT_TIMESTAMP,
    updated_at timestamp with time zone DEFAULT CURRENT_TIMESTAMP,
    custom_role_id uuid,
    name character varying(255),
    created_by_user_id uuid,
    role_id uuid NOT NULL,
    workspace_role_id uuid NOT NULL
);


--
-- Name: webhooks; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.webhooks (
    id uuid NOT NULL,
    tenant_id uuid NOT NULL,
    event_type character varying(50) NOT NULL,
    url text NOT NULL,
    secret text NOT NULL,
    is_active boolean,
    retry_count integer,
    created_at timestamp with time zone DEFAULT now()
);


--
-- Name: workspace_roles; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.workspace_roles (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    tenant_id uuid NOT NULL,
    master_role_id uuid,
    custom_role_name character varying(100),
    custom_role_description text,
    is_system_role boolean DEFAULT false,
    created_by_user_id uuid,
    created_at timestamp with time zone DEFAULT now(),
    updated_at timestamp with time zone DEFAULT now(),
    CONSTRAINT chk_custom_role_has_base CHECK ((((is_system_role = true) AND (custom_role_name IS NULL)) OR ((is_system_role = false) AND (custom_role_name IS NOT NULL) AND (master_role_id IS NOT NULL))))
);


--
-- Name: agent_executions agent_executions_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.agent_executions
    ADD CONSTRAINT agent_executions_pkey PRIMARY KEY (id);


--
-- Name: agent_sessions agent_sessions_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.agent_sessions
    ADD CONSTRAINT agent_sessions_pkey PRIMARY KEY (id);


--
-- Name: agent_versions agent_versions_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.agent_versions
    ADD CONSTRAINT agent_versions_pkey PRIMARY KEY (id);


--
-- Name: agents agents_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.agents
    ADD CONSTRAINT agents_pkey PRIMARY KEY (id);


--
-- Name: api_keys api_keys_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.api_keys
    ADD CONSTRAINT api_keys_pkey PRIMARY KEY (id);


--
-- Name: audit_logs audit_logs_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.audit_logs
    ADD CONSTRAINT audit_logs_pkey PRIMARY KEY (id);


--
-- Name: builder_versions builder_versions_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.builder_versions
    ADD CONSTRAINT builder_versions_pkey PRIMARY KEY (id);


--
-- Name: builders builders_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.builders
    ADD CONSTRAINT builders_pkey PRIMARY KEY (id);


--
-- Name: execution_plans execution_plans_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.execution_plans
    ADD CONSTRAINT execution_plans_pkey PRIMARY KEY (id);


--
-- Name: execution_steps execution_steps_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.execution_steps
    ADD CONSTRAINT execution_steps_pkey PRIMARY KEY (id);


--
-- Name: external_integrations external_integrations_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.external_integrations
    ADD CONSTRAINT external_integrations_pkey PRIMARY KEY (id);


--
-- Name: feature_flags feature_flags_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.feature_flags
    ADD CONSTRAINT feature_flags_pkey PRIMARY KEY (id);


--
-- Name: instruction_validations instruction_validations_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.instruction_validations
    ADD CONSTRAINT instruction_validations_pkey PRIMARY KEY (id);


--
-- Name: master_permission_menu master_permission_menu_name_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.master_permission_menu
    ADD CONSTRAINT master_permission_menu_name_key UNIQUE (name);


--
-- Name: master_permission_menu master_permission_menu_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.master_permission_menu
    ADD CONSTRAINT master_permission_menu_pkey PRIMARY KEY (id);


--
-- Name: master_roles master_roles_keycloak_role_name_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.master_roles
    ADD CONSTRAINT master_roles_keycloak_role_name_key UNIQUE (keycloak_role_name);


--
-- Name: master_roles master_roles_name_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.master_roles
    ADD CONSTRAINT master_roles_name_key UNIQUE (name);


--
-- Name: master_roles master_roles_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.master_roles
    ADD CONSTRAINT master_roles_pkey PRIMARY KEY (id);


--
-- Name: permissions permissions_name_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.permissions
    ADD CONSTRAINT permissions_name_key UNIQUE (name);


--
-- Name: permissions permissions_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.permissions
    ADD CONSTRAINT permissions_pkey PRIMARY KEY (id);


--
-- Name: policy_rules policy_rules_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.policy_rules
    ADD CONSTRAINT policy_rules_pkey PRIMARY KEY (id);


--
-- Name: prompt_logs prompt_logs_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.prompt_logs
    ADD CONSTRAINT prompt_logs_pkey PRIMARY KEY (id);


--
-- Name: query_cache query_cache_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.query_cache
    ADD CONSTRAINT query_cache_pkey PRIMARY KEY (id);


--
-- Name: role_permission_menu_mapping role_permission_menu_mapping_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.role_permission_menu_mapping
    ADD CONSTRAINT role_permission_menu_mapping_pkey PRIMARY KEY (id);


--
-- Name: role_permission_menu_mapping role_permission_menu_mapping_role_id_permission_id_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.role_permission_menu_mapping
    ADD CONSTRAINT role_permission_menu_mapping_role_id_permission_id_key UNIQUE (workspace_role_id, permission_id);


--
-- Name: role_permissions role_permissions_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.role_permissions
    ADD CONSTRAINT role_permissions_pkey PRIMARY KEY (id);


--
-- Name: roles roles_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.roles
    ADD CONSTRAINT roles_pkey PRIMARY KEY (id);


--
-- Name: safety_flags safety_flags_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.safety_flags
    ADD CONSTRAINT safety_flags_pkey PRIMARY KEY (id);


--
-- Name: schema_attributes schema_attributes_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.schema_attributes
    ADD CONSTRAINT schema_attributes_pkey PRIMARY KEY (id);


--
-- Name: schema_entities schema_entities_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.schema_entities
    ADD CONSTRAINT schema_entities_pkey PRIMARY KEY (id);


--
-- Name: schema_overrides schema_overrides_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.schema_overrides
    ADD CONSTRAINT schema_overrides_pkey PRIMARY KEY (id);


--
-- Name: schema_relationships schema_relationships_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.schema_relationships
    ADD CONSTRAINT schema_relationships_pkey PRIMARY KEY (id);


--
-- Name: schema_snapshots schema_snapshots_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.schema_snapshots
    ADD CONSTRAINT schema_snapshots_pkey PRIMARY KEY (id);


--
-- Name: template_versions template_versions_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.template_versions
    ADD CONSTRAINT template_versions_pkey PRIMARY KEY (id);


--
-- Name: templates templates_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.templates
    ADD CONSTRAINT templates_pkey PRIMARY KEY (id);


--
-- Name: tenant_data_sources tenant_data_sources_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tenant_data_sources
    ADD CONSTRAINT tenant_data_sources_pkey PRIMARY KEY (id);


--
-- Name: tenant_memberships tenant_memberships_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tenant_memberships
    ADD CONSTRAINT tenant_memberships_pkey PRIMARY KEY (id);


--
-- Name: tenant_schema_versions tenant_schema_versions_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tenant_schema_versions
    ADD CONSTRAINT tenant_schema_versions_pkey PRIMARY KEY (id);


--
-- Name: tenant_schema_versions tenant_schema_versions_tenant_id_version_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tenant_schema_versions
    ADD CONSTRAINT tenant_schema_versions_tenant_id_version_key UNIQUE (tenant_id, version);


--
-- Name: tenant_template_clones tenant_template_clones_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tenant_template_clones
    ADD CONSTRAINT tenant_template_clones_pkey PRIMARY KEY (id);


--
-- Name: tenants tenants_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tenants
    ADD CONSTRAINT tenants_pkey PRIMARY KEY (id);


--
-- Name: tenants tenants_slug_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tenants
    ADD CONSTRAINT tenants_slug_key UNIQUE (slug);


--
-- Name: usage_metrics usage_metrics_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.usage_metrics
    ADD CONSTRAINT usage_metrics_pkey PRIMARY KEY (id);


--
-- Name: users users_keycloak_id_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.users
    ADD CONSTRAINT users_keycloak_id_key UNIQUE (keycloak_id);


--
-- Name: users users_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.users
    ADD CONSTRAINT users_pkey PRIMARY KEY (id);


--
-- Name: users users_tenant_id_email_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.users
    ADD CONSTRAINT users_tenant_id_email_key UNIQUE (tenant_id, email);


--
-- Name: webhooks webhooks_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.webhooks
    ADD CONSTRAINT webhooks_pkey PRIMARY KEY (id);


--
-- Name: workspace_roles workspace_roles_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.workspace_roles
    ADD CONSTRAINT workspace_roles_pkey PRIMARY KEY (id);


--
-- Name: workspace_roles workspace_roles_tenant_id_custom_role_name_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.workspace_roles
    ADD CONSTRAINT workspace_roles_tenant_id_custom_role_name_key UNIQUE (tenant_id, custom_role_name);


--
-- Name: idx_agent_executions_agent_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_agent_executions_agent_id ON public.agent_executions USING btree (agent_id);


--
-- Name: idx_agent_executions_status; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_agent_executions_status ON public.agent_executions USING btree (status);


--
-- Name: idx_agent_executions_tenant_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_agent_executions_tenant_id ON public.agent_executions USING btree (tenant_id);


--
-- Name: idx_agent_sessions_tenant_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_agent_sessions_tenant_id ON public.agent_sessions USING btree (tenant_id);


--
-- Name: idx_agents_status; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_agents_status ON public.agents USING btree (status);


--
-- Name: idx_agents_tenant_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_agents_tenant_id ON public.agents USING btree (tenant_id);


--
-- Name: idx_audit_logs_created_at; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_audit_logs_created_at ON public.audit_logs USING btree (created_at);


--
-- Name: idx_audit_logs_tenant_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_audit_logs_tenant_id ON public.audit_logs USING btree (tenant_id);


--
-- Name: idx_master_roles_hierarchy; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_master_roles_hierarchy ON public.master_roles USING btree (hierarchy_level);


--
-- Name: idx_master_roles_keycloak; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_master_roles_keycloak ON public.master_roles USING btree (keycloak_role_name);


--
-- Name: idx_master_roles_tenant; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_master_roles_tenant ON public.master_roles USING btree (tenant_id);


--
-- Name: idx_permission_menu_category; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_permission_menu_category ON public.master_permission_menu USING btree (menu_category);


--
-- Name: idx_permission_menu_is_menu_item; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_permission_menu_is_menu_item ON public.master_permission_menu USING btree (is_menu_item);


--
-- Name: idx_permission_menu_parent; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_permission_menu_parent ON public.master_permission_menu USING btree (parent_menu_id);


--
-- Name: idx_permissions_route; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_permissions_route ON public.permissions USING btree (route);


--
-- Name: idx_role_permission_mapping_permission; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_role_permission_mapping_permission ON public.role_permission_menu_mapping USING btree (permission_id);


--
-- Name: idx_role_permission_mapping_role; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_role_permission_mapping_role ON public.role_permission_menu_mapping USING btree (workspace_role_id);


--
-- Name: idx_tenants_consumer; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_tenants_consumer ON public.tenants USING btree (consumer_id);


--
-- Name: idx_users_created_by; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_users_created_by ON public.users USING btree (created_by_user_id);


--
-- Name: idx_users_keycloak_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_users_keycloak_id ON public.users USING btree (keycloak_id);


--
-- Name: idx_users_role; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_users_role ON public.users USING btree (role_id);


--
-- Name: idx_users_tenant_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_users_tenant_id ON public.users USING btree (tenant_id);


--
-- Name: idx_users_workspace_role; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_users_workspace_role ON public.users USING btree (workspace_role_id);


--
-- Name: idx_workspace_roles_master; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_workspace_roles_master ON public.workspace_roles USING btree (master_role_id);


--
-- Name: idx_workspace_roles_system_unique; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX idx_workspace_roles_system_unique ON public.workspace_roles USING btree (tenant_id, master_role_id) WHERE (is_system_role = true);


--
-- Name: idx_workspace_roles_tenant; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_workspace_roles_tenant ON public.workspace_roles USING btree (tenant_id);


--
-- Name: ix_agent_version_unique; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX ix_agent_version_unique ON public.agent_versions USING btree (agent_id, version_number);


--
-- Name: ix_api_keys_key_hash; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_api_keys_key_hash ON public.api_keys USING btree (key_hash);


--
-- Name: ix_builder_version_unique; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX ix_builder_version_unique ON public.builder_versions USING btree (builder_id, version_number);


--
-- Name: ix_feature_flags_tenant_key; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX ix_feature_flags_tenant_key ON public.feature_flags USING btree (tenant_id, feature_key);


--
-- Name: ix_instruction_validations_tenant; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_instruction_validations_tenant ON public.instruction_validations USING btree (tenant_id, created_at);


--
-- Name: ix_prompt_logs_tenant_created; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_prompt_logs_tenant_created ON public.prompt_logs USING btree (tenant_id, created_at);


--
-- Name: ix_query_cache_query_hash; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_query_cache_query_hash ON public.query_cache USING btree (query_hash);


--
-- Name: ix_query_cache_tenant_hash; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_query_cache_tenant_hash ON public.query_cache USING btree (tenant_id, query_hash);


--
-- Name: ix_role_permissions_role_perm; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX ix_role_permissions_role_perm ON public.role_permissions USING btree (role_id, permission_id);


--
-- Name: ix_schema_entities_tenant_snapshot; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_schema_entities_tenant_snapshot ON public.schema_entities USING btree (tenant_id, snapshot_id);


--
-- Name: ix_tenant_memberships_user_tenant; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX ix_tenant_memberships_user_tenant ON public.tenant_memberships USING btree (user_id, tenant_id);


--
-- Name: ix_usage_metrics_tenant_period; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_usage_metrics_tenant_period ON public.usage_metrics USING btree (tenant_id, period_start);


--
-- Name: ix_webhooks_tenant; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_webhooks_tenant ON public.webhooks USING btree (tenant_id);


--
-- Name: agent_sessions update_agent_sessions_updated_at; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER update_agent_sessions_updated_at BEFORE UPDATE ON public.agent_sessions FOR EACH ROW EXECUTE FUNCTION public.update_updated_at_column();


--
-- Name: agents update_agents_updated_at; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER update_agents_updated_at BEFORE UPDATE ON public.agents FOR EACH ROW EXECUTE FUNCTION public.update_updated_at_column();


--
-- Name: tenants update_tenants_updated_at; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER update_tenants_updated_at BEFORE UPDATE ON public.tenants FOR EACH ROW EXECUTE FUNCTION public.update_updated_at_column();


--
-- Name: users update_users_updated_at; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON public.users FOR EACH ROW EXECUTE FUNCTION public.update_updated_at_column();


--
-- Name: agent_executions agent_executions_agent_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.agent_executions
    ADD CONSTRAINT agent_executions_agent_id_fkey FOREIGN KEY (agent_id) REFERENCES public.agents(id) ON DELETE CASCADE;


--
-- Name: agent_executions agent_executions_tenant_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.agent_executions
    ADD CONSTRAINT agent_executions_tenant_id_fkey FOREIGN KEY (tenant_id) REFERENCES public.tenants(id) ON DELETE CASCADE;


--
-- Name: agent_executions agent_executions_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.agent_executions
    ADD CONSTRAINT agent_executions_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id);


--
-- Name: agent_sessions agent_sessions_agent_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.agent_sessions
    ADD CONSTRAINT agent_sessions_agent_id_fkey FOREIGN KEY (agent_id) REFERENCES public.agents(id) ON DELETE SET NULL;


--
-- Name: agent_sessions agent_sessions_tenant_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.agent_sessions
    ADD CONSTRAINT agent_sessions_tenant_id_fkey FOREIGN KEY (tenant_id) REFERENCES public.tenants(id) ON DELETE CASCADE;


--
-- Name: agent_sessions agent_sessions_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.agent_sessions
    ADD CONSTRAINT agent_sessions_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id);


--
-- Name: agent_versions agent_versions_agent_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.agent_versions
    ADD CONSTRAINT agent_versions_agent_id_fkey FOREIGN KEY (agent_id) REFERENCES public.agents(id) ON DELETE CASCADE;


--
-- Name: agents agents_builder_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.agents
    ADD CONSTRAINT agents_builder_id_fkey FOREIGN KEY (builder_id) REFERENCES public.builders(id) ON DELETE SET NULL;


--
-- Name: agents agents_created_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.agents
    ADD CONSTRAINT agents_created_by_fkey FOREIGN KEY (created_by) REFERENCES public.users(id);


--
-- Name: agents agents_template_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.agents
    ADD CONSTRAINT agents_template_id_fkey FOREIGN KEY (template_id) REFERENCES public.templates(id) ON DELETE SET NULL;


--
-- Name: agents agents_tenant_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.agents
    ADD CONSTRAINT agents_tenant_id_fkey FOREIGN KEY (tenant_id) REFERENCES public.tenants(id) ON DELETE CASCADE;


--
-- Name: api_keys api_keys_tenant_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.api_keys
    ADD CONSTRAINT api_keys_tenant_id_fkey FOREIGN KEY (tenant_id) REFERENCES public.tenants(id) ON DELETE CASCADE;


--
-- Name: api_keys api_keys_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.api_keys
    ADD CONSTRAINT api_keys_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id) ON DELETE CASCADE;


--
-- Name: audit_logs audit_logs_tenant_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.audit_logs
    ADD CONSTRAINT audit_logs_tenant_id_fkey FOREIGN KEY (tenant_id) REFERENCES public.tenants(id) ON DELETE SET NULL;


--
-- Name: audit_logs audit_logs_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.audit_logs
    ADD CONSTRAINT audit_logs_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id) ON DELETE SET NULL;


--
-- Name: builder_versions builder_versions_builder_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.builder_versions
    ADD CONSTRAINT builder_versions_builder_id_fkey FOREIGN KEY (builder_id) REFERENCES public.builders(id) ON DELETE CASCADE;


--
-- Name: execution_plans execution_plans_agent_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.execution_plans
    ADD CONSTRAINT execution_plans_agent_id_fkey FOREIGN KEY (agent_id) REFERENCES public.agents(id) ON DELETE CASCADE;


--
-- Name: execution_steps execution_steps_execution_plan_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.execution_steps
    ADD CONSTRAINT execution_steps_execution_plan_id_fkey FOREIGN KEY (execution_plan_id) REFERENCES public.execution_plans(id) ON DELETE CASCADE;


--
-- Name: external_integrations external_integrations_tenant_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.external_integrations
    ADD CONSTRAINT external_integrations_tenant_id_fkey FOREIGN KEY (tenant_id) REFERENCES public.tenants(id) ON DELETE CASCADE;


--
-- Name: feature_flags feature_flags_tenant_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.feature_flags
    ADD CONSTRAINT feature_flags_tenant_id_fkey FOREIGN KEY (tenant_id) REFERENCES public.tenants(id) ON DELETE CASCADE;


--
-- Name: master_roles fk_master_roles_created_by; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.master_roles
    ADD CONSTRAINT fk_master_roles_created_by FOREIGN KEY (created_by_user_id) REFERENCES public.users(id) ON DELETE SET NULL;


--
-- Name: role_permission_menu_mapping fk_role_permission_workspace_role; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.role_permission_menu_mapping
    ADD CONSTRAINT fk_role_permission_workspace_role FOREIGN KEY (workspace_role_id) REFERENCES public.workspace_roles(id) ON DELETE CASCADE;


--
-- Name: users fk_users_role; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.users
    ADD CONSTRAINT fk_users_role FOREIGN KEY (role_id) REFERENCES public.master_roles(id) ON DELETE RESTRICT;


--
-- Name: users fk_users_workspace_role; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.users
    ADD CONSTRAINT fk_users_workspace_role FOREIGN KEY (workspace_role_id) REFERENCES public.workspace_roles(id) ON DELETE RESTRICT;


--
-- Name: instruction_validations instruction_validations_tenant_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.instruction_validations
    ADD CONSTRAINT instruction_validations_tenant_id_fkey FOREIGN KEY (tenant_id) REFERENCES public.tenants(id) ON DELETE CASCADE;


--
-- Name: master_permission_menu master_permission_menu_parent_menu_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.master_permission_menu
    ADD CONSTRAINT master_permission_menu_parent_menu_id_fkey FOREIGN KEY (parent_menu_id) REFERENCES public.master_permission_menu(id) ON DELETE CASCADE;


--
-- Name: master_roles master_roles_tenant_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.master_roles
    ADD CONSTRAINT master_roles_tenant_id_fkey FOREIGN KEY (tenant_id) REFERENCES public.tenants(id) ON DELETE CASCADE;


--
-- Name: policy_rules policy_rules_tenant_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.policy_rules
    ADD CONSTRAINT policy_rules_tenant_id_fkey FOREIGN KEY (tenant_id) REFERENCES public.tenants(id) ON DELETE CASCADE;


--
-- Name: prompt_logs prompt_logs_agent_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.prompt_logs
    ADD CONSTRAINT prompt_logs_agent_id_fkey FOREIGN KEY (agent_id) REFERENCES public.agents(id) ON DELETE SET NULL;


--
-- Name: prompt_logs prompt_logs_tenant_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.prompt_logs
    ADD CONSTRAINT prompt_logs_tenant_id_fkey FOREIGN KEY (tenant_id) REFERENCES public.tenants(id) ON DELETE SET NULL;


--
-- Name: query_cache query_cache_tenant_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.query_cache
    ADD CONSTRAINT query_cache_tenant_id_fkey FOREIGN KEY (tenant_id) REFERENCES public.tenants(id) ON DELETE CASCADE;


--
-- Name: role_permission_menu_mapping role_permission_menu_mapping_permission_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.role_permission_menu_mapping
    ADD CONSTRAINT role_permission_menu_mapping_permission_id_fkey FOREIGN KEY (permission_id) REFERENCES public.master_permission_menu(id) ON DELETE CASCADE;


--
-- Name: role_permissions role_permissions_permission_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.role_permissions
    ADD CONSTRAINT role_permissions_permission_id_fkey FOREIGN KEY (permission_id) REFERENCES public.permissions(id) ON DELETE CASCADE;


--
-- Name: role_permissions role_permissions_role_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.role_permissions
    ADD CONSTRAINT role_permissions_role_id_fkey FOREIGN KEY (role_id) REFERENCES public.roles(id) ON DELETE CASCADE;


--
-- Name: roles roles_tenant_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.roles
    ADD CONSTRAINT roles_tenant_id_fkey FOREIGN KEY (tenant_id) REFERENCES public.tenants(id) ON DELETE CASCADE;


--
-- Name: safety_flags safety_flags_agent_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.safety_flags
    ADD CONSTRAINT safety_flags_agent_id_fkey FOREIGN KEY (agent_id) REFERENCES public.agents(id) ON DELETE CASCADE;


--
-- Name: safety_flags safety_flags_resolved_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.safety_flags
    ADD CONSTRAINT safety_flags_resolved_by_fkey FOREIGN KEY (resolved_by) REFERENCES public.users(id) ON DELETE SET NULL;


--
-- Name: schema_attributes schema_attributes_entity_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.schema_attributes
    ADD CONSTRAINT schema_attributes_entity_id_fkey FOREIGN KEY (entity_id) REFERENCES public.schema_entities(id) ON DELETE CASCADE;


--
-- Name: schema_entities schema_entities_snapshot_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.schema_entities
    ADD CONSTRAINT schema_entities_snapshot_id_fkey FOREIGN KEY (snapshot_id) REFERENCES public.schema_snapshots(id) ON DELETE CASCADE;


--
-- Name: schema_entities schema_entities_tenant_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.schema_entities
    ADD CONSTRAINT schema_entities_tenant_id_fkey FOREIGN KEY (tenant_id) REFERENCES public.tenants(id) ON DELETE CASCADE;


--
-- Name: schema_overrides schema_overrides_created_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.schema_overrides
    ADD CONSTRAINT schema_overrides_created_by_fkey FOREIGN KEY (created_by) REFERENCES public.users(id);


--
-- Name: schema_overrides schema_overrides_tenant_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.schema_overrides
    ADD CONSTRAINT schema_overrides_tenant_id_fkey FOREIGN KEY (tenant_id) REFERENCES public.tenants(id) ON DELETE CASCADE;


--
-- Name: schema_relationships schema_relationships_snapshot_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.schema_relationships
    ADD CONSTRAINT schema_relationships_snapshot_id_fkey FOREIGN KEY (snapshot_id) REFERENCES public.schema_snapshots(id) ON DELETE CASCADE;


--
-- Name: schema_relationships schema_relationships_source_entity_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.schema_relationships
    ADD CONSTRAINT schema_relationships_source_entity_id_fkey FOREIGN KEY (source_entity_id) REFERENCES public.schema_entities(id) ON DELETE CASCADE;


--
-- Name: schema_relationships schema_relationships_target_entity_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.schema_relationships
    ADD CONSTRAINT schema_relationships_target_entity_id_fkey FOREIGN KEY (target_entity_id) REFERENCES public.schema_entities(id) ON DELETE CASCADE;


--
-- Name: schema_snapshots schema_snapshots_data_source_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.schema_snapshots
    ADD CONSTRAINT schema_snapshots_data_source_id_fkey FOREIGN KEY (data_source_id) REFERENCES public.tenant_data_sources(id) ON DELETE CASCADE;


--
-- Name: schema_snapshots schema_snapshots_tenant_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.schema_snapshots
    ADD CONSTRAINT schema_snapshots_tenant_id_fkey FOREIGN KEY (tenant_id) REFERENCES public.tenants(id) ON DELETE CASCADE;


--
-- Name: template_versions template_versions_template_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.template_versions
    ADD CONSTRAINT template_versions_template_id_fkey FOREIGN KEY (template_id) REFERENCES public.templates(id) ON DELETE CASCADE;


--
-- Name: tenant_data_sources tenant_data_sources_tenant_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tenant_data_sources
    ADD CONSTRAINT tenant_data_sources_tenant_id_fkey FOREIGN KEY (tenant_id) REFERENCES public.tenants(id) ON DELETE CASCADE;


--
-- Name: tenant_memberships tenant_memberships_role_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tenant_memberships
    ADD CONSTRAINT tenant_memberships_role_id_fkey FOREIGN KEY (role_id) REFERENCES public.roles(id) ON DELETE SET NULL;


--
-- Name: tenant_memberships tenant_memberships_tenant_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tenant_memberships
    ADD CONSTRAINT tenant_memberships_tenant_id_fkey FOREIGN KEY (tenant_id) REFERENCES public.tenants(id) ON DELETE CASCADE;


--
-- Name: tenant_memberships tenant_memberships_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tenant_memberships
    ADD CONSTRAINT tenant_memberships_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id) ON DELETE CASCADE;


--
-- Name: tenant_schema_versions tenant_schema_versions_tenant_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tenant_schema_versions
    ADD CONSTRAINT tenant_schema_versions_tenant_id_fkey FOREIGN KEY (tenant_id) REFERENCES public.tenants(id) ON DELETE CASCADE;


--
-- Name: tenant_schema_versions tenant_schema_versions_uploaded_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tenant_schema_versions
    ADD CONSTRAINT tenant_schema_versions_uploaded_by_fkey FOREIGN KEY (uploaded_by) REFERENCES public.users(id);


--
-- Name: tenant_template_clones tenant_template_clones_created_agent_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tenant_template_clones
    ADD CONSTRAINT tenant_template_clones_created_agent_id_fkey FOREIGN KEY (created_agent_id) REFERENCES public.agents(id) ON DELETE SET NULL;


--
-- Name: tenant_template_clones tenant_template_clones_created_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tenant_template_clones
    ADD CONSTRAINT tenant_template_clones_created_by_fkey FOREIGN KEY (created_by) REFERENCES public.users(id);


--
-- Name: tenant_template_clones tenant_template_clones_template_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tenant_template_clones
    ADD CONSTRAINT tenant_template_clones_template_id_fkey FOREIGN KEY (template_id) REFERENCES public.templates(id) ON DELETE CASCADE;


--
-- Name: tenant_template_clones tenant_template_clones_tenant_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tenant_template_clones
    ADD CONSTRAINT tenant_template_clones_tenant_id_fkey FOREIGN KEY (tenant_id) REFERENCES public.tenants(id) ON DELETE CASCADE;


--
-- Name: tenants tenants_consumer_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tenants
    ADD CONSTRAINT tenants_consumer_id_fkey FOREIGN KEY (consumer_id) REFERENCES public.users(id) ON DELETE SET NULL;


--
-- Name: tenants tenants_parent_tenant_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tenants
    ADD CONSTRAINT tenants_parent_tenant_id_fkey FOREIGN KEY (parent_tenant_id) REFERENCES public.tenants(id) ON DELETE SET NULL;


--
-- Name: usage_metrics usage_metrics_tenant_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.usage_metrics
    ADD CONSTRAINT usage_metrics_tenant_id_fkey FOREIGN KEY (tenant_id) REFERENCES public.tenants(id) ON DELETE CASCADE;


--
-- Name: users users_created_by_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.users
    ADD CONSTRAINT users_created_by_user_id_fkey FOREIGN KEY (created_by_user_id) REFERENCES public.users(id) ON DELETE SET NULL;


--
-- Name: users users_custom_role_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.users
    ADD CONSTRAINT users_custom_role_id_fkey FOREIGN KEY (custom_role_id) REFERENCES public.roles(id) ON DELETE SET NULL;


--
-- Name: users users_tenant_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.users
    ADD CONSTRAINT users_tenant_id_fkey FOREIGN KEY (tenant_id) REFERENCES public.tenants(id) ON DELETE CASCADE;


--
-- Name: webhooks webhooks_tenant_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.webhooks
    ADD CONSTRAINT webhooks_tenant_id_fkey FOREIGN KEY (tenant_id) REFERENCES public.tenants(id) ON DELETE CASCADE;


--
-- Name: workspace_roles workspace_roles_created_by_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.workspace_roles
    ADD CONSTRAINT workspace_roles_created_by_user_id_fkey FOREIGN KEY (created_by_user_id) REFERENCES public.users(id) ON DELETE SET NULL;


--
-- Name: workspace_roles workspace_roles_master_role_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.workspace_roles
    ADD CONSTRAINT workspace_roles_master_role_id_fkey FOREIGN KEY (master_role_id) REFERENCES public.master_roles(id) ON DELETE RESTRICT;


--
-- Name: workspace_roles workspace_roles_tenant_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.workspace_roles
    ADD CONSTRAINT workspace_roles_tenant_id_fkey FOREIGN KEY (tenant_id) REFERENCES public.tenants(id) ON DELETE CASCADE;


--
-- Name: agent_executions; Type: ROW SECURITY; Schema: public; Owner: -
--

ALTER TABLE public.agent_executions ENABLE ROW LEVEL SECURITY;

--
-- Name: agent_sessions; Type: ROW SECURITY; Schema: public; Owner: -
--

ALTER TABLE public.agent_sessions ENABLE ROW LEVEL SECURITY;

--
-- Name: agents; Type: ROW SECURITY; Schema: public; Owner: -
--

ALTER TABLE public.agents ENABLE ROW LEVEL SECURITY;

--
-- Name: audit_logs; Type: ROW SECURITY; Schema: public; Owner: -
--

ALTER TABLE public.audit_logs ENABLE ROW LEVEL SECURITY;

--
-- Name: agent_executions tenant_isolation_policy; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY tenant_isolation_policy ON public.agent_executions USING ((tenant_id = (current_setting('app.current_tenant'::text, true))::uuid));


--
-- Name: agent_sessions tenant_isolation_policy; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY tenant_isolation_policy ON public.agent_sessions USING ((tenant_id = (current_setting('app.current_tenant'::text, true))::uuid));


--
-- Name: agents tenant_isolation_policy; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY tenant_isolation_policy ON public.agents USING ((tenant_id = (current_setting('app.current_tenant'::text, true))::uuid));


--
-- Name: audit_logs tenant_isolation_policy; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY tenant_isolation_policy ON public.audit_logs USING ((tenant_id = (current_setting('app.current_tenant'::text, true))::uuid));


--
-- Name: tenant_schema_versions tenant_isolation_policy; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY tenant_isolation_policy ON public.tenant_schema_versions USING ((tenant_id = (current_setting('app.current_tenant'::text, true))::uuid));


--
-- Name: users tenant_isolation_policy; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY tenant_isolation_policy ON public.users USING ((tenant_id = (current_setting('app.current_tenant'::text, true))::uuid));


--
-- Name: tenant_schema_versions; Type: ROW SECURITY; Schema: public; Owner: -
--

ALTER TABLE public.tenant_schema_versions ENABLE ROW LEVEL SECURITY;

--
-- Name: users; Type: ROW SECURITY; Schema: public; Owner: -
--

ALTER TABLE public.users ENABLE ROW LEVEL SECURITY;

--
-- PostgreSQL database dump complete
--

\unrestrict wGS6598aG29UPuoWmQvw5JljTRl3QFrhzxuNgYxoQeHqRFKKvVByeEEY8S2mUnI

