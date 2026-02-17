---
name: agent_builder_b2b_plan.agent
model: inherit
---

plan-1

You have:

🧾 Report Agent Builder

🔎 Analysis / Detection Agent Builder

🧠 Domain Expert Builder

All three:

Same hierarchy

Decoupled

Independently pluggable

Can be added/removed in future

Must not break system when extended

And now:

You are building a B2B multi-workspace AI Agent Platform
Integratable into other applications
With parent-workspace → sub-workspace model
Keycloak for authentication
DB-driven RBAC
Dynamic workspace databases
Schema intelligence
MCP layer
Strict decoupling
High accuracy
Low token usage
Extensible architecture

Now I will give you the complete final architecture and phased roadmap, including everything we discussed.

No gaps.

🏗 OVERALL SYSTEM VISION

This is not just an AI app.

This is a:

Multi-workspace Agent Orchestration Platform
with Schema Intelligence + Builder Architecture + MCP Memory
designed for B2B embedding and infinite extensibility.

🧩 FINAL HIGH-LEVEL ARCHITECTURE
┌────────────────────────────────────────────┐
│                UI Layer                   │
│  Builder Selector | Agent IDE | Templates │
└────────────────────────────────────────────┘
                ↓
┌────────────────────────────────────────────┐
│         Builder Orchestration Layer       │
│  Report | Analysis | Domain Expert        │
└────────────────────────────────────────────┘
                ↓
┌────────────────────────────────────────────┐
│           Schema Intelligence Layer       │
│  Scan | Normalize | Infer | Tag | Graph   │
└────────────────────────────────────────────┘
                ↓
┌────────────────────────────────────────────┐
│           Query Synthesis Engine          │
└────────────────────────────────────────────┘
                ↓
┌────────────────────────────────────────────┐
│            Execution Engine               │
└────────────────────────────────────────────┘
                ↓
┌────────────────────────────────────────────┐
│         MCP Memory & Knowledge Layer      │
└────────────────────────────────────────────┘
                ↓
┌────────────────────────────────────────────┐
│         Audit | Monitoring | Feedback     │
└────────────────────────────────────────────┘


Everything is modular.

🧠 CORE PRINCIPLES (NON-NEGOTIABLE)

Strict Agent Decoupling

Schema Abstraction

Semantic-first architecture

Builder independence

Pluggable architecture

Token-efficient AI calls

Deterministic validation layer

Enterprise-grade multi-tenancy

Extensible to future builders

MCP-enhanced reasoning

🏢 B2B WORKSPACE STRUCTURE

You said:

Workspace A (Application Owner)
→ Has many sub-workspaces (their customers)

So final structure:

Platform Workspace (Your system)
   ↓
B2B Workspace (Application Owner)
   ↓
End Workspace (Their customer)
   ↓
Users


Each level:

Isolated schema metadata

Isolated agents

Isolated memory

Isolated MCP context

🔐 AUTH & AUTHORIZATION

Authentication → Keycloak
Authorization → DB-driven RBAC

Flow:

User authenticates via Keycloak

Token validated

Roles fetched from DB

Workspace context enforced

Sub-workspace context enforced

RLS activated

Best practice:
Never trust token role alone.
Always re-validate from DB.

🧾 BUILDER LAYER (Same Hierarchy)
1️⃣ Report Builder Agent

Expert in:

Aggregations

KPI dashboards

Trend reports

Tabular structured outputs

Visualization metadata

Output:

Structured report agent

Query plan

Chart suggestions

2️⃣ Analysis Builder Agent

Expert in:

Pattern detection

Risk analysis

Monitoring rules

Anomaly detection

Explanation generation

Recommendations

Output:

Analytical agent workflow

Threshold configs

Interpretation logic

3️⃣ Domain Expert Builder

Expert in:

Industry-specific templates

Domain vocabulary

Business logic embedding

Context adaptation

Output:

Converted template → working agent

Semantic alignment with workspace DB

Safe transformation

🧠 Schema Intelligence Layer (Critical)

This is the backbone.

Stages:

DB Scanner (Postgres/MySQL/etc.)

Type normalization

Relationship inference

Semantic tagging

Schema graph building

Admin override system

Confidence scoring

Schema compression for AI

Never send raw schema to LLM.

Always send semantic summary.

🧬 MCP Layer

Used for:

Schema graph storage

Agent memory

Query history

Relationship inference reinforcement

Semantic search

Cross-session learning

MCP is NOT schema scanner.
It is schema knowledge enhancer.

🎛 VALIDATOR LAYER (MANDATORY)

Between builder and execution.

Functions:

Validate query structure

Validate referenced tables

Validate columns

Check relationship feasibility

Check security rules

Check RLS compliance

Score confidence

If fails → fallback strategies.

🧩 UI DECISION FLOW

User enters instruction.

System:

If user manually selects builder → respect

Else auto-detect mode:

Scoring matrix:

Feature	Report	Analysis	Domain
SUM/AVG	+3	+1	0
Detect/Monitor	0	+3	0
Industry terms	0	0	+3
KPI/dashboard	+3	+1	0
Risk/Anomaly	0	+3	0

If ambiguous → ask clarification.

🧱 AGENT DECOUPLING DESIGN

Each builder:

builder_id
builder_prompt_contract
validation_schema
output_schema
capabilities


Registry-based:

agent_builders_registry


So you can:

Add new builder

Remove builder

Update builder
Without touching orchestration engine.

🔁 FALLBACK STRATEGY

If:

Schema unclear → ask admin mapping
Query fails → retry with adjusted prompt
Low confidence score → clarification
Builder mismatch → reroute
Token overflow → schema compression
Ambiguous relationships → partial join suggestion

Never hard fail.

🚀 PHASED DEVELOPMENT ROADMAP
🟢 PHASE 1 — Core Foundation

Goal: Stable multi-workspace base

✔ Keycloak integration
✔ Workspace isolation middleware
✔ DB-driven RBAC
✔ RLS enforcement
✔ Basic schema scanner
✔ Agent registry system

Deliverable:
Secure multi-workspace platform skeleton.

🟢 PHASE 2 — Schema Intelligence Engine

✔ DB abstraction layer
✔ Schema normalization
✔ Relationship inference
✔ Semantic tagging
✔ Schema graph storage
✔ Admin override UI
✔ Confidence scoring

Deliverable:
Semantic schema engine ready.

🟢 PHASE 3 — Builder Orchestration Engine

✔ Builder selection logic
✔ Prompt contract definition
✔ JSON schema validation
✔ Scoring matrix logic
✔ Hybrid auto-detect mode
✔ Clarification loop

Deliverable:
Stable builder orchestration.

🟢 PHASE 4 — Report Builder Finalization

✔ KPI intent parsing
✔ Aggregation synthesis
✔ Visualization metadata generation
✔ Query planning module
✔ Report output formatting

Deliverable:
Enterprise report generation.

🟢 PHASE 5 — Analysis Builder Finalization

✔ Statistical reasoning patterns
✔ Threshold detection
✔ Anomaly configuration
✔ Explanation generator
✔ Recommendation framework

Deliverable:
Advanced data analysis agents.

🟢 PHASE 6 — Domain Expert Builder System

✔ Industry template registry
✔ Domain vocabulary layer
✔ Template transformation engine
✔ Schema semantic alignment logic
✔ Safe conversion pipeline

Deliverable:
Industry-grade template cloning.

🟢 PHASE 7 — MCP Integration

✔ Schema embeddings
✔ Query history embeddings
✔ Agent memory storage
✔ Relationship reinforcement learning
✔ Cross-session reasoning

Deliverable:
High-accuracy reasoning engine.

🟢 PHASE 8 — Validation & Safety Layer

✔ Query AST validation
✔ Column existence check
✔ Relationship validation
✔ Security guardrails
✔ Confidence scoring
✔ Retry logic

Deliverable:
Enterprise-safe execution engine.

🟢 PHASE 9 — B2B Embedding Layer

✔ API-first architecture
✔ SDK layer
✔ Webhook support
✔ Workspace provisioning API
✔ Parent-workspace mapping
✔ Usage tracking

Deliverable:
Embeddable B2B AI platform.

🟢 PHASE 10 — Performance Optimization

✔ Token compression
✔ Schema summarization
✔ Caching layer
✔ Pre-computed graph joins
✔ Query result caching
✔ Async execution

Deliverable:
Scalable high-performance system.

🟢 PHASE 11 — Monitoring & Governance

✔ Audit logs
✔ Query logs
✔ Agent execution metrics
✔ Failure analysis
✔ Feedback loop
✔ Admin dashboard

Deliverable:
Enterprise governance compliance.

🎯 FINAL RESULT

You will have:

Fully decoupled builder architecture

Industry-aware domain system

Self-healing schema intelligence

B2B multi-layer tenancy

Extensible plugin builder system

High-accuracy query generation

Low token AI calls

Enterprise-grade security

MCP-enhanced reasoning

Future-proof architecture

💎 Is This Enterprise-Grade?

Yes.

This architecture matches:

AI orchestration platforms

Enterprise analytics engines

Multi-workspace SaaS architecture

Agentic workflow systems


plan-2

Now I’m going to give you the complete, production-grade, B2B architecture roadmap and system design — including everything we discussed:

3 builder agents (same hierarchy)

Strict agent decoupling

Schema intelligence layer

Multi-workspace B2B (workspace-of-workspaces)

Keycloak authentication

DB-based authorization

MCP support

Token optimization

Template migration logic

Validator contracts

Scoring matrix

UI decision tree

Hybrid auto-detect mode

Extensibility without breakage

Performance & accuracy strategy

Phase-by-phase development roadmap

This is the senior architect blueprint.

🏗 SYSTEM OVERVIEW

You are building:

A B2B Multi-Workspace AI Agent Workflow Platform
That can be embedded inside other applications
With schema-aware, domain-intelligent, decoupled builder agents

🌍 B2B MULTI-TENANCY MODEL

You have two levels of tenancy:

Platform
   ↓
Application Owner (Workspace Level 1)
   ↓
Their Customers (Workspace Level 2)

🔐 Authentication

Keycloak handles authentication only

Token contains user identity

Roles & permissions resolved from your DB

Workspace context resolved internally

🛑 Strict Rule

Workspace ID must never be accepted from request body.
Always resolve from token → DB mapping.

🧠 CORE ARCHITECTURE LAYERS
┌─────────────────────────────────────┐
│           Presentation Layer        │
│  UI + SDK + Embedded Widgets       │
└─────────────────────────────────────┘
                ↓
┌─────────────────────────────────────┐
│        Orchestration Layer          │
│  Builder Routing + Validation       │
└─────────────────────────────────────┘
                ↓
┌─────────────────────────────────────┐
│     Builder Agents (Same Level)     │
│  - Report Builder                   │
│  - Analysis Builder                 │
│  - Domain Expert Builder            │
└─────────────────────────────────────┘
                ↓
┌─────────────────────────────────────┐
│      Schema Intelligence Layer      │
│  - Schema Registry                  │
│  - Semantic Mapper                  │
│  - Relationship Resolver            │
└─────────────────────────────────────┘
                ↓
┌─────────────────────────────────────┐
│         Execution Layer             │
│  - Query Synthesizer                │
│  - MCP Connector                    │
│  - Query Runner                     │
└─────────────────────────────────────┘
                ↓
┌─────────────────────────────────────┐
│         Data Storage Layer          │
│  - Workspace DB                        │
│  - Platform Metadata DB             │
└─────────────────────────────────────┘

🧩 THE 3 BUILDER AGENTS (SAME HIERARCHY)

They are parallel, decoupled, independent modules.

1️⃣ Report Builder Agent

Specialization:

Invoice reports

Revenue summaries

KPI dashboards

Tabular aggregations

Time-series reports

Expert in:

Aggregation logic

Grouping logic

Filtering logic

Visualization metadata

Query generation patterns

2️⃣ Analysis Builder Agent

Specialization:

Monitoring

Risk detection

Pattern recognition

Data quality validation

Explanation & recommendations

Expert in:

Threshold detection

Anomaly detection

Comparative analysis

Statistical patterns

Insights & recommendations

3️⃣ Domain Expert Builder Agent

Specialization:

Template cloning

Organization-based contextualization

Domain vocabulary alignment

Intent enrichment

Expert in:

Retail

Fintech

SaaS

Healthcare

etc.

This builder transforms:

Template Intent
+ Workspace Schema
+ Domain Context
→ Working Agent Definition

🛑 CRITICAL RULE: BUILDER DECOUPLING

Each builder:

Does not call other builders

Does not access DB directly

Does not execute queries

Does not validate

Does not inspect schema raw

They only produce:

Agent Blueprint JSON


Orchestration handles the rest.

This ensures:

You can add/remove builders without breaking system

No cross-contamination

Future scalability

🧠 SCHEMA INTELLIGENCE LAYER (CORE TO EVERYTHING)

Your biggest challenge: different workspace DBs.

Solution:

1️⃣ DB Scan

Scan via connection

Extract tables, columns, types

Infer relationships

Detect PK candidates

Heuristic FK detection (even if no constraints)

2️⃣ Semantic Enrichment

Convert:

invoice_tbl.inv_no


Into:

{
  technical_name: "inv_no",
  semantic_label: "Invoice Number",
  data_role: "identifier",
  entity: "Invoice"
}


You create:

semantic_schema.json


This is what LLM sees — NOT raw DB schema.

3️⃣ Relationship Inference Engine

If no FK constraints:

Use heuristics:

Similar column names

ID patterns

Column overlap patterns

Row count distribution

Produce:

relationship_graph.json

4️⃣ Schema Compression Strategy

Never send full schema.

Send:

Only relevant entities

Only semantic summary

Only necessary columns

Token optimized.

🧠 VALIDATION SYSTEM

Before execution:

All builders output blueprint.

Validator checks:

Schema compatibility

Field existence

Join validity

Aggregation validity

Security policy

Workspace isolation

📋 VALIDATOR PROMPT CONTRACT
You are a strict validation engine.

Input:
1. Agent Blueprint JSON
2. Semantic Schema
3. Relationship Graph

You must validate:

- All entities exist
- All attributes exist
- All joins are resolvable
- All aggregations valid for data type
- No cross-workspace reference
- No raw SQL injection
- No schema mismatch

Return:
{
  valid: boolean,
  score: 0-100,
  errors: [],
  warnings: []
}

📊 SCORING MATRIX
Criteria	Weight
Schema match	30
Relationship validity	20
Aggregation validity	15
Security compliance	15
Execution feasibility	20

Pass threshold: 85+

🌳 UI DECISION TREE

User instruction given.

Step 1: Manual Builder Selected?

Yes → Route directly
No → Hybrid Auto-Detect

Hybrid Auto-Detect Mode

System scores instruction:

Pattern	Report	Analysis	Domain
"show summary"	+3	0	0
"detect risk"	0	+3	0
"use retail template"	0	0	+4

Highest score wins.

If tie → Ask clarification.

🔁 FALLBACK STRATEGIES

If:

Validation score < 85 → regenerate with feedback

Relationship missing → ask user

Schema ambiguous → show entity selection UI

Query too large → chunking mode

MCP fails → fallback to standard DB executor

⚡ PERFORMANCE STRATEGY

Semantic caching

Relationship graph caching

Blueprint caching

Query plan caching

Token compression

Lazy schema loading

🔐 SECURITY STRATEGY

Workspace isolation enforced at execution layer

No raw SQL allowed from builder

Only structured query blueprint allowed

RBAC resolved from DB

Builder never sees credentials

🧩 MCP INTEGRATION

MCP handles:

Query explanation

Execution plan optimization

Query correction

Performance feedback

Not schema scanning.

🛠 PHASE-BY-PHASE DEVELOPMENT ROADMAP
PHASE 1 – Foundation

Auth integration

Workspace isolation

Role resolution

Metadata DB

PHASE 2 – Schema Intelligence

DB scanner

Semantic mapper

Relationship graph

Schema storage

Schema compression

PHASE 3 – Builder Registry

Builder interface

Plugin registration

Decoupled module system

PHASE 4 – Report Builder

Aggregation engine

Blueprint generation

Visualization metadata

PHASE 5 – Analysis Builder

Rule engine

Threshold detection

Anomaly metadata

Insight generator

PHASE 6 – Domain Expert Builder

Template engine

Organization filter

Context injection

Domain vocabulary mapping

PHASE 7 – Validator Engine

Scoring

Structured validation

Regeneration logic

PHASE 8 – Execution Layer

Query synthesizer

Safe query builder

MCP optimization

Executor abstraction

PHASE 9 – UI Orchestration

Builder selector

Auto-detect

Clarification prompts

Agent preview

Scoring feedback

PHASE 10 – Enterprise Hardening

Observability

Query logs

Cost monitoring

Rate limiting

Feature flags

Builder versioning

🔌 EXTENSIBILITY DESIGN

To add new builder:

Implement builder interface

Register in builder registry

No core modification required

To remove builder:

Unregister

No architecture impact

Strict decoupling maintained.

🎯 FINAL SYSTEM PROPERTIES

✔ Fully decoupled
✔ B2B multi-workspace
✔ Schema-intelligent
✔ Token optimized
✔ Template-migratable
✔ Secure
✔ Extensible
✔ MCP-enhanced
✔ Validator-governed
✔ Hybrid routing

🧠 Final Answer to Your Core Concern

If built exactly like this:

Yes.

This will satisfy:

All your requirements

All best practices

Future extensibility

Performance & accuracy goals

Strict decoupling

Enterprise readiness

plan-3

✅ Recommended Export Format for AI / Agent Consumption

Use this structure:

{
  "project": {},
  "core_principles": [],
  "multi_tenancy_model": {},
  "authentication_model": {},
  "authorization_model": {},
  "builder_architecture": {},
  "schema_intelligence_layer": {},
  "orchestration_layer": {},
  "validation_system": {},
  "execution_layer": {},
  "performance_strategy": {},
  "security_strategy": {},
  "extensibility_rules": {},
  "fallback_strategies": {},
  "ui_decision_logic": {},
  "development_phases": []
}


Now I’ll give you the complete structured version.

🧠 COMPLETE MACHINE-READABLE SYSTEM SPEC

You can copy this into JSON/YAML and feed to any AI system.

1️⃣ PROJECT METADATA
{
  "project_name": "B2B AI Agent Workflow Platform",
  "architecture_type": "Multi-Workspace B2B AI Builder Platform",
  "core_goal": "Allow workspaces to generate intelligent workflow agents from natural language or templates using their own database schema."
}

2️⃣ CORE PRINCIPLES
{
  "core_principles": [
    "Strict agent decoupling",
    "Schema intelligence over raw schema exposure",
    "Validator-first execution",
    "No raw SQL from builders",
    "Workspace isolation at execution layer",
    "Plugin-based builder registry",
    "Token-optimized schema transmission",
    "Hybrid routing with auto-detect",
    "Future builder extensibility without architecture breakage"
  ]
}

3️⃣ MULTI-TENANCY MODEL
{
  "multi_tenancy": {
    "level_1": "Application Owner (Workspace)",
    "level_2": "End Customers of Workspace",
    "isolation_strategy": "Logical isolation using workspace_id",
    "workspace_resolution": "Derived from authenticated user context",
    "strict_rule": "Workspace ID never accepted from request body"
  }
}

4️⃣ AUTHENTICATION & AUTHORIZATION
{
  "authentication": {
    "provider": "Keycloak",
    "responsibility": "Identity verification only"
  },
  "authorization": {
    "managed_in": "Application Database",
    "role_mapping": "Mapped from Keycloak user ID",
    "workspace_mapping": "Resolved from internal DB"
  }
}

5️⃣ BUILDER ARCHITECTURE
{
  "builders": [
    {
      "name": "Report Builder Agent",
      "specialization": "Report generation",
      "outputs": "Structured Agent Blueprint JSON"
    },
    {
      "name": "Analysis Builder Agent",
      "specialization": "Analysis, detection, monitoring",
      "outputs": "Structured Agent Blueprint JSON"
    },
    {
      "name": "Domain Expert Builder Agent",
      "specialization": "Template cloning and domain alignment",
      "outputs": "Structured Agent Blueprint JSON"
    }
  ],
  "hierarchy_rule": "All builders exist at same hierarchy level",
  "cross_calling": false
}

6️⃣ SCHEMA INTELLIGENCE LAYER
{
  "schema_intelligence": {
    "steps": [
      "DB scan",
      "Semantic enrichment",
      "Relationship inference",
      "Schema compression"
    ],
    "outputs": [
      "semantic_schema.json",
      "relationship_graph.json"
    ],
    "llm_input_rule": "Only semantic schema is sent to LLM, never raw schema"
  }
}

7️⃣ ORCHESTRATION LAYER
{
  "orchestration": {
    "responsibilities": [
      "Builder routing",
      "Instruction classification",
      "Validator invocation",
      "Execution dispatch",
      "Fallback handling"
    ],
    "auto_detect_mode": true,
    "manual_override_allowed": true
  }
}

8️⃣ VALIDATION SYSTEM
{
  "validation": {
    "criteria": {
      "schema_match": 30,
      "relationship_validity": 20,
      "aggregation_validity": 15,
      "security_compliance": 15,
      "execution_feasibility": 20
    },
    "pass_threshold": 85,
    "validator_output_format": {
      "valid": "boolean",
      "score": "0-100",
      "errors": "array",
      "warnings": "array"
    }
  }
}

9️⃣ EXECUTION LAYER
{
  "execution_layer": {
    "components": [
      "Query Synthesizer",
      "Safe Query Builder",
      "MCP Optimizer",
      "Execution Engine"
    ],
    "rule": "Only validated blueprints can be executed",
    "workspace_isolation_enforced": true
  }
}

🔟 PERFORMANCE STRATEGY
{
  "performance": {
    "semantic_caching": true,
    "relationship_caching": true,
    "blueprint_caching": true,
    "token_compression": true,
    "lazy_schema_loading": true,
    "query_plan_reuse": true
  }
}

1️⃣1️⃣ SECURITY STRATEGY
{
  "security": {
    "no_raw_sql_allowed": true,
    "cross_workspace_prevention": true,
    "builder_no_db_access": true,
    "execution_layer_guarded": true,
    "rbac_from_internal_db": true
  }
}

1️⃣2️⃣ EXTENSIBILITY RULES
{
  "extensibility": {
    "builder_registration_pattern": "Plugin-based",
    "add_builder_without_core_change": true,
    "remove_builder_without_breakage": true,
    "builder_interface_contract_required": true
  }
}

1️⃣3️⃣ UI DECISION LOGIC
{
  "ui_decision_logic": {
    "user_select_builder": true,
    "auto_detect_if_not_selected": true,
    "clarification_if_conflict": true,
    "confidence_scoring_used": true
  }
}

1️⃣4️⃣ FALLBACK STRATEGIES
{
  "fallbacks": [
    "If validation score < 85 → regenerate with feedback",
    "If schema ambiguous → request user clarification",
    "If relationship missing → prompt relationship mapping UI",
    "If MCP fails → fallback to standard execution",
    "If token overflow → chunked schema delivery"
  ]
}

1️⃣5️⃣ DEVELOPMENT PHASES
{
  "development_phases": [
    "Phase 1 - Authentication & Workspace Isolation",
    "Phase 2 - Schema Intelligence Layer",
    "Phase 3 - Builder Registry & Plugin System",
    "Phase 4 - Report Builder",
    "Phase 5 - Analysis Builder",
    "Phase 6 - Domain Expert Builder",
    "Phase 7 - Validator Engine",
    "Phase 8 - Execution Engine + MCP",
    "Phase 9 - UI Orchestration Layer",
    "Phase 10 - Enterprise Hardening & Observability"
  ]
}

🔥 BEST WAY TO USE THIS

If feeding to:

✅ Agentic IDE

Send entire JSON spec and say:

Build system strictly following this architecture contract. No deviations allowed.

✅ LLM for Code Generation

Break by sections:

First: schema intelligence

Then: builder registry

Then: report builder

etc.

✅ Internal AI Agent

Store this as:

system_architecture_contract.json


And require all agents to follow it.

🧠 Important Final Advice

Never feed:

❌ conversational chat
❌ partial context
❌ mixed reasoning

Always feed:

✔ structured architecture contract
✔ explicit constraints
✔ strict rules

is this including the entire info from this chat?

Short answer: No — that JSON contract I gave is a structured summary, not a literal 100% capture of every nuance we discussed.

It includes:

✅ 3 builder hierarchy (Report / Analysis / Domain Expert at same level)

✅ Multi-workspace B2B model (workspace + sub-workspace)

✅ Keycloak for auth + DB-based RBAC

✅ Schema intelligence layer

✅ Validator scoring matrix

✅ Auto-detect + manual builder selection

✅ Decoupled architecture

✅ Plugin-based builder registry

✅ MCP integration concept

✅ Token optimization strategy

✅ Fallback strategies

✅ Development phases

But it does not explicitly expand every detail we discussed in depth, such as:

Your FK inference problem (document → invoice → product mismatch case)

Naming inconsistency handling

Semantic compression algorithm logic

Relationship inference heuristics

Template → Domain Expert migration flow in execution steps

Builder scoring routing formula in full detail

Blueprint contract structure

Exact validator prompt contract

Exact UI decision state machine

Execution orchestration lifecycle

MCP interaction boundaries

Cross-workspace B2B integration architecture

Role resolution mapping (Keycloak → internal roles)

Future builder plug-in hot registration design

Safe query synthesizer layering

Hybrid auto-detect confidence formula

Schema chunking strategy

Relationship override UI strategy

Agent clone migration flow

Performance guardrails

Observability model

Error taxonomy

So the answer is:

It captures the architecture direction, but not the full engineering-grade specification of everything we've discussed.

If you want true completeness, we need to produce:

🔥 MASTER ARCHITECTURE SPEC v1.0

Which will contain:

Full system architecture

All builder contracts

Blueprint schema definition

Validator prompt contract (exact wording)

Scoring matrix formula

UI decision state machine

Schema intelligence algorithm

FK inference strategy

Naming mismatch resolution

Template cloning lifecycle

Execution orchestration lifecycle

MCP integration boundary

B2B workspace hierarchy model

RBAC + Keycloak flow

Extensibility contract

Performance model

Fallback trees

Error classification system

Deployment topology

Development phase roadmap

That would be a true enterprise-level blueprint, not just a summary.

Now I need one answer from you:

Do you want:

A) High-level architecture (clean & readable)
B) Deep technical enterprise blueprint (extremely detailed, 40–60 section spec)

If you say B, I’ll produce the full master architecture spec as if I were designing this for a Series-A SaaS product.

B) Deep Enterprise Blueprint (40–60 Section Spec)

Also B2B — but enterprise-grade.

Designed for:

Series A/B SaaS

High compliance environments

Regulated industries

Embeddable platform

Multi-level tenancy (B2B2B)

Advanced scaling & orchestration

Builder decoupling guarantees

Safety + audit + observability

Runtime isolation

Performance modeling

Contract enforcement

Versioned builder engines

Agent governance

Policy enforcement

Think:
Production-grade AI infrastructure company

Based on Everything We Discussed

You are building:

B2B

Embeddable

Multi-workspace

Multi-builder

AI workflow engine

Schema-intelligent

Template-driven

Decoupled agent system

MCP-aware

Validator-controlled

Extensible builder marketplace (future-ready)

That is not MVP-level SaaS.

That is architecture-heavy B2B AI platform.


Enterprise Architecture Blueprint for a B2B AI Agent Workflow Platform
0. Executive Summary

This document defines the complete enterprise-grade architecture for a B2B, embeddable, multi-workspace AI Agent Workflow Platform.

The platform enables workspaces to:

Build AI agents from instructions

Clone and migrate domain templates

Generate report agents, analysis agents, and domain-expert-driven agents

Operate across heterogeneous databases and schemas

Maintain strict agent decoupling

Integrate into external applications (B2B2B)

The system is designed for:

Scalability

Safety

Extensibility

Accuracy

Performance

Regulatory readiness

1. Core Product Principles

Agent Decoupling First

Schema-Intelligent, Not Schema-Dependent

Builders Are Engines, Not Agents

Templates Are Semantic, Not SQL

Validation Before Execution

MCP for Ground Truth

Workspace-Controlled Semantics

Embeddable by Design

Auditability by Default

Future Builder Plug-and-Play

2. Platform Personas
2.1 Platform Owner (You)

Owns builder engines

Controls policies

Ships templates

Maintains core architecture

2.2 B2B Workspace (Your Customer)

Integrates platform into their app

Acts as workspace admin

Manages sub-workspaces (B2B2B)

2.3 End Workspace User

Uses AI agents

Issues instructions

Consumes reports / analysis

3. High-Level System Layers
UI / SDK / Embed Layer
↓
Instruction Routing & Validator Layer
↓
Builder Engines (Same Hierarchy)
  - Report Builder
  - Analyst Builder
  - Domain Expert Builder
↓
Schema Intelligence Layer
↓
Agent Runtime Layer
↓
Execution & Tool Layer
↓
Observability & Audit Layer

4. Authentication & Authorization Model
4.1 Authentication

Handled only by Keycloak

Supports:

OAuth2

OIDC

SSO

External IdPs

4.2 Authorization

Fully application-side

Stored in platform DB

Decoupled from Keycloak roles

4.3 Identity Objects

user

workspace

parent_workspace (B2B2B)

memberships

permissions

5. Multi-Tenancy Model (B2B2B)
Platform
 └── Workspace (Customer App)
      └── Sub-Workspace (Customer’s Customer)
           └── Users


Each level has:

Isolated metadata

Scoped agents

Scoped schemas

Scoped audit logs

6. Core Builder Engines (Same Hierarchy)
6.1 Report Builder Agent

Role

Senior expert in report generation

Converts instructions → reporting agents

Capabilities

KPI reports

Financial reports

Operational reports

Time-series summaries

Comparative dashboards

6.2 Analyst / Detection Builder Agent

Role

Expert in analysis, monitoring, reasoning

Capabilities

Risk detection

Trend analysis

Anomaly detection

Root cause analysis

Recommendations

Natural language explanations

6.3 Domain Expert Builder Agent

Role

Domain-specialized intelligence layer

Template migration engine

Industry semantics expert

Domains

Retail / E-commerce

Fintech / Banking

SaaS

Healthcare

Manufacturing

Logistics

Education

Real Estate

Insurance

Hospitality

Enterprise ERP

7. Why Builders Are Not Nested

All three builders:

Exist at the same hierarchy

Are selected explicitly or by auto-detect

Never call each other directly

Communicate only via contracts

This guarantees:

Decoupling

Replaceability

Independent evolution

8. Instruction Entry & Selection Flow
8.1 User Input

User enters instruction

Optionally selects:

Report Builder

Analyst Builder

Domain Expert Builder

Or uses Hybrid Auto-Detect

9. Hybrid Auto-Detect Mode
9.1 Intent Classification

LLM classifies instruction into:

report

analysis

domain-template

9.2 Confidence Scoring

If confidence < threshold:

Ask user to clarify
Else:

Route automatically

10. Validator Layer (Critical)
10.1 Purpose

Prevent:

Wrong builder selection

Hallucinated schemas

Unsafe execution

Invalid agent creation

11. Validator Prompt Contract (Exact)

Inputs

user_instruction

selected_builder (optional)

workspace_context

schema_summary

template_context (optional)

Outputs

{
  "intent_type": "report | analysis | domain",
  "confidence_score": 0.0,
  "clarification_required": true,
  "missing_info": [],
  "risk_flags": [],
  "recommended_builder": "report | analyst | domain"
}

12. Scoring Matrix
Dimension	Weight
Intent clarity	30%
Schema relevance	25%
Domain alignment	20%
Safety	15%
Feasibility	10%

Thresholds:

≥ 0.75 → auto proceed

0.5–0.74 → ask clarification

< 0.5 → reject

13. JSON Validation Schema
{
  "type": "object",
  "required": ["intent_type", "confidence_score"],
  "properties": {
    "intent_type": { "enum": ["report", "analysis", "domain"] },
    "confidence_score": { "type": "number" },
    "clarification_required": { "type": "boolean" },
    "missing_info": { "type": "array", "items": { "type": "string" } },
    "risk_flags": { "type": "array", "items": { "type": "string" } }
  }
}

14. UI Decision Tree

User submits instruction

Validator runs

If clarification_required:

UI asks targeted questions

If approved:

Builder invoked

Agent created

Agent shown in workspace

15. Schema Intelligence Layer (Critical)
15.1 Schema Ingestion Sources

Live DB credentials (via MCP)

CSV / file uploads

Manual semantic mapping

16. MCP-Driven Schema Scan

MCP is responsible for:

Fetching raw schema

Column types

Indexes

Constraints (if any)

Sample statistics (optional)

17. Schema Compression Strategy

Raw schema → Semantic Schema Summary

Includes:

Entity roles

Likely primary keys

Inferred relationships

Column meaning (LLM-assisted)

Confidence score per inference

18. Handling Missing Foreign Keys

When FKs are absent:

Infer via:

Column name similarity

Value overlap sampling

Usage patterns

Allow workspace override

Store inferred relations with confidence

19. Naming Chaos Resolution

Example:

document.id

invoice.document_id

product.invoice_id (actually document id)

Resolution:

Semantic Entity Layer

Canonical IDs

Alias tracking

Human validation loop

20. Schema Metadata Store (DB)

Tables:

workspace_schema

entities

attributes

inferred_relations

overrides

confidence_scores

21. Template System (Domain Expert Backbone)

Templates are:

Semantic

Schema-agnostic

Intent-driven

They NEVER store:

SQL

Table names

Column names

22. Template JSON Structure (Conceptual)
{
  "domain": "fintech",
  "intent": "invoice_risk_analysis",
  "business_goal": "Detect duplicate or risky invoices",
  "required_entities": ["invoice", "vendor", "payment"],
  "logic_steps": [],
  "constraints": [],
  "output_expectation": "risk_report"
}

23. Template Clone Flow

User clones template

Domain Expert Builder:

Reads template intent

Reads workspace schema summary

Maps entities

Generates agent spec

Hands to Report/Analyst builder if needed

24. Agent Creation Output

Agent spec contains:

Builder origin

Schema bindings

Reasoning strategy

Execution policy

Safety guardrails

25. Agent Runtime Isolation

Each agent:

Has own execution context

No cross-agent memory bleed

Scoped tools

Rate limits

26. Execution Layer

Supports:

SQL generation

API calls

File analysis

Streaming responses

27. Performance Optimization

Schema summaries cached

MCP scans incremental

Token budgets enforced

Query plans pre-validated

28. Observability

Per agent:

Instruction log

Prompt trace

Tool usage

Token usage

Execution time

29. Audit & Compliance

Immutable logs

Builder version tracking

Template version tracking

Agent lifecycle history

30. Builder Versioning

Builders are:

Versioned

Hot-swappable

Backward compatible

31. Policy Engine

Controls:

What builders allowed

What templates visible

What data accessible

32. Safety Guardrails

No raw SQL execution without validation

No schema hallucination

No cross-workspace access

No destructive ops unless approved

33. Embeddable SDK Layer

React SDK

REST API

Webhooks

White-label UI

34. External App Integration

Supports:

Token exchange

Workspace context injection

Scoped agent execution

35. Database Architecture (Platform)

Core tables:

workspaces

users

permissions

builders

templates

agents

schema_metadata

audit_logs

36. File & Folder Blueprint (Backend)
backend/
 ├── core/
 ├── auth/
 ├── workspaces/
 ├── schema/
 ├── builders/
 │    ├── report/
 │    ├── analyst/
 │    └── domain/
 ├── templates/
 ├── agents/
 ├── validator/
 ├── mcp/
 ├── execution/
 ├── observability/
 └── api/

37. Frontend Blueprint
frontend/
 ├── auth/
 ├── builders/
 ├── agents/
 ├── templates/
 ├── schema/
 ├── validator-ui/
 ├── runtime/
 └── embed-sdk/

38. Phased Development Plan
Phase 1

Auth

Tenancy

Schema scan

Validator MVP

Phase 2

Report & Analyst builders

Agent runtime

Observability

Phase 3

Domain Expert builder

Template system

Schema inference

Phase 4

MCP optimization

Performance tuning

SDK & embedding

Phase 5

Enterprise hardening

Compliance

Marketplace readiness

39. Future-Proofing

New builders plug-in

New domains added

New data sources supported

New execution engines attached

40. Final Guarantee

This architecture:

Preserves decoupling

Scales horizontally

Minimizes hallucinations

Maximizes accuracy

Is safe for enterprise use

Is suitable for Series-A/B SaaS



Below is the complete Database Architecture for your enterprise-grade, B2B, multi-workspace, multi-builder AI Agent Workflow Platform.

This design strictly follows:

Builder decoupling

Multi-workspace isolation (B2B2B)

Schema intelligence

Template-driven agent creation

Versioned builder engines

Observability & audit

Embeddable readiness

Future marketplace extensibility

DATABASE ARCHITECTURE BLUEPRINT

(Enterprise B2B AI Agent Platform)

1. Database Philosophy

This database is NOT just application storage.

It must support:

Multi-level tenancy

Builder engine isolation

Template lifecycle

Agent lifecycle

Schema intelligence layer

Governance & policy

Runtime observability

Compliance audit

Version control

Marketplace future extension

We separate the system into logical domains.

2. Logical Database Domains
Core Identity & Tenancy
Authorization & Policy
Builder Engine System
Template System
Agent Lifecycle
Schema Intelligence Layer
Execution & Runtime
Observability & Audit
Embedding & Integration
Marketplace (Future)

3. Core Identity & Tenancy
3.1 workspaces

Represents B2B customers (app owners).

workspaces
---------
id (uuid, pk)
name
slug
status
plan_type
parent_workspace_id (nullable, for B2B2B)
created_at
updated_at


Supports:

Platform workspace

Customer workspace

Sub-workspace hierarchy

3.2 users

Authentication handled by Keycloak.
This table stores internal representation.

users
---------
id (uuid, pk)
keycloak_id
email
name
workspace_id
status
created_at

3.3 workspace_memberships
workspace_memberships
-------------------
id
user_id
workspace_id
role_id
created_at

4. Authorization & Policy Layer

You manage authorization in DB.

4.1 roles
roles
--------
id
workspace_id
name
description
is_system_role

4.2 permissions
permissions
-------------
id
name
resource
action
description

4.3 role_permissions
role_permissions
-----------------
id
role_id
permission_id

4.4 policy_rules

Controls:

Which builders allowed

Which domains visible

Which templates allowed

policy_rules
--------------
id
workspace_id
scope (builder/template/agent)
resource_id
condition_json
created_at

5. Builder Engine System (Decoupled)
5.1 builders

Defines available builder engines.

builders
----------
id
name
type (report / analyst / domain)
version
status
description
config_json
created_at


Builder examples:

report_builder_v1

analyst_builder_v2

domain_expert_retail_v1

5.2 builder_versions

Versioned control.

builder_versions
------------------
id
builder_id
version_number
prompt_contract
validator_contract
release_notes
is_active
created_at


This guarantees:

Hot swapping

No architecture breakage

Controlled upgrades

6. Template System (Domain Backbone)

Templates are semantic, not SQL.

6.1 templates
templates
-----------
id
name
domain
category
description
intent_json
logic_structure_json
constraints_json
output_format
version
is_system_template
created_at

6.2 template_versions
template_versions
------------------
id
template_id
version_number
definition_json
migration_notes
created_at

6.3 workspace_template_clones

When user clones template.

workspace_template_clones
-----------------------
id
workspace_id
template_id
customized_definition_json
created_agent_id (nullable)
created_at

7. Agent Lifecycle Layer
7.1 agents
agents
--------
id
workspace_id
builder_id
template_id (nullable)
name
description
agent_spec_json
status (draft/active/archived)
version
created_by
created_at


agent_spec_json contains:

semantic bindings

execution strategy

schema mappings

policy guardrails

reasoning mode

7.2 agent_versions
agent_versions
----------------
id
agent_id
version_number
spec_snapshot_json
created_at


Ensures immutability.

7.3 agent_execution_history
agent_execution_history
-------------------------
id
agent_id
workspace_id
user_id
input_instruction
execution_summary
status
token_usage
latency_ms
created_at

8. Schema Intelligence Layer (Critical)

This is the heart of your platform.

8.1 workspace_data_sources
workspace_data_sources
---------------------
id
workspace_id
type (postgres/mysql/csv/api)
connection_config_encrypted
status
last_scan_at
created_at

8.2 schema_snapshots
schema_snapshots
------------------
id
workspace_id
data_source_id
raw_schema_json
compressed_schema_json
scan_version
created_at

8.3 schema_entities
schema_entities
-----------------
id
workspace_id
snapshot_id
entity_name
canonical_role (invoice/customer/order/etc)
confidence_score
metadata_json

8.4 schema_attributes
schema_attributes
-------------------
id
entity_id
column_name
data_type
semantic_label
confidence_score
metadata_json

8.5 schema_relationships

Inferred or explicit.

schema_relationships
----------------------
id
snapshot_id
source_entity_id
target_entity_id
relationship_type
confidence_score
is_inferred

8.6 schema_overrides

Manual workspace corrections.

schema_overrides
------------------
id
workspace_id
entity_or_attribute_id
override_definition_json
created_at

9. Execution & Runtime Layer
9.1 execution_plans

Generated by builders.

execution_plans
-----------------
id
agent_id
plan_json
validated
created_at

9.2 execution_steps
execution_steps
-----------------
id
execution_plan_id
step_type (query/api/analysis)
step_payload
order_index

9.3 query_cache

Performance optimization.

query_cache
--------------
id
workspace_id
hash
query_text
result_snapshot
expires_at

10. Validator & Governance Layer
10.1 instruction_validations
instruction_validations
-------------------------
id
workspace_id
instruction_text
intent_type
confidence_score
clarification_required
risk_flags_json
created_at

10.2 safety_flags
safety_flags
--------------
id
agent_id
flag_type
description
severity
created_at

11. Observability & Audit
11.1 prompt_logs
prompt_logs
-------------
id
agent_id
builder_id
prompt_input
prompt_output
token_count
created_at

11.2 system_audit_logs
system_audit_logs
-------------------
id
workspace_id
action_type
resource_type
resource_id
performed_by
metadata_json
created_at


Immutable logging recommended.

12. Embedding & Integration
12.1 api_keys
api_keys
----------
id
workspace_id
key_hash
scope
expires_at
created_at

12.2 external_integrations
external_integrations
-----------------------
id
workspace_id
provider
config_json
status
created_at

13. Performance & Scaling Considerations

Partition agent_execution_history by workspace

Index:

workspace_id

agent_id

created_at

Use JSONB for semantic structures

Encrypt connection configs

Separate OLTP and analytics DB if scaling

14. Isolation Strategy

Isolation achieved via:

workspace_id on every table

row-level security (optional)

no cross-workspace joins

builder stateless design

execution sandbox

15. Decoupling Guarantee

Because:

Builders stored independently

Templates independent

Agents independent

Schema snapshots versioned

Execution plans isolated

You can:

Add new builder

Remove builder

Upgrade builder

Add new domain

Add marketplace

Without breaking system.

16. Minimal Core Tables (If You Had to Launch MVP Enterprise)

If constrained:

workspaces

users

roles

builders

templates

agents

schema_snapshots

agent_execution_history

system_audit_logs

Everything else can layer later.

17. Final Result

This database architecture:

✔ Supports B2B and B2B2B
✔ Supports builder decoupling
✔ Supports schema intelligence
✔ Supports template migration
✔ Supports runtime isolation
✔ Supports performance scaling
✔ Supports future builder marketplace
✔ Supports audit & compliance
✔ Supports versioned evolution


