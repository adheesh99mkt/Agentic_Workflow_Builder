# 🏗️ AI Platform Architecture

## System Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────────┐
│                           FRONTEND LAYER                                 │
│  ┌────────────────────────────────────────────────────────────────┐    │
│  │  React + TypeScript + Vite                                      │    │
│  │  - Login (Keycloak)                                             │    │
│  │  - Dashboard                                                    │    │
│  │  - Agent Creation Wizard                                        │    │
│  │  - Execution Results                                            │    │
│  │  - Schema Upload                                                │    │
│  └────────────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
                                    │ HTTPS
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                        AUTHENTICATION LAYER                              │
│  ┌────────────────────────────────────────────────────────────────┐    │
│  │  Keycloak (Identity Provider)                                   │    │
│  │  - Realm: ai-platform                                           │    │
│  │  - Clients: frontend-client, backend-client                     │    │
│  │  - Roles: platform_admin, workspace_admin, workspace_user, etc.       │    │
│  │  - Groups: workspace_<slug> with workspace_id attribute               │    │
│  │  - JWT Tokens with workspace_id claim                              │    │
│  └────────────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
                                    │ JWT Token
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                          MIDDLEWARE LAYER                                │
│  ┌──────────────────────┐  ┌──────────────────────────────────────┐    │
│  │  Auth Middleware     │  │  Workspace Isolation Middleware          │    │
│  │  - Verify JWT        │  │  - Validate workspace exists             │    │
│  │  - Extract claims    │  │  - Validate user exists               │    │
│  │  - Check roles       │  │  - Set RLS context                    │    │
│  └──────────────────────┘  └──────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                          API LAYER (FastAPI)                             │
│  ┌────────────┬────────────┬────────────┬────────────┬────────────┐    │
│  │  Workspaces   │   Users    │  Schema    │   Agents   │ Executions │    │
│  │   API      │    API     │    API     │    API     │    API     │    │
│  └────────────┴────────────┴────────────┴────────────┴────────────┘    │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
                    ┌───────────────┼───────────────┐
                    ▼               ▼               ▼
┌──────────────────────┐  ┌──────────────────┐  ┌──────────────────────┐
│  SCHEMA VALIDATOR    │  │  AGENT ENGINES   │  │  DB ADAPTERS         │
│                      │  │                  │  │                      │
│  - CSV validation    │  │  ┌────────────┐  │  │  ┌────────────────┐ │
│  - FK integrity      │  │  │  Report    │  │  │  │  PostgreSQL    │ │
│  - JSON structure    │  │  │  Agent     │  │  │  │  Reader        │ │
│  - Normalization     │  │  └────────────┘  │  │  └────────────────┘ │
│  - Versioning        │  │  ┌────────────┐  │  │  ┌────────────────┐ │
│                      │  │  │  Analysis  │  │  │  │  MySQL         │ │
│                      │  │  │  Agent     │  │  │  │  Reader (stub) │ │
│                      │  │  │  (stub)    │  │  │  └────────────────┘ │
│                      │  │  └────────────┘  │  │                      │
└──────────────────────┘  └──────────────────┘  └──────────────────────┘
                                    │
                                    ▼
                          ┌──────────────────┐
                          │  OpenAI GPT-4    │
                          │  - Intent        │
                          │  - SQL Gen       │
                          │  - Explanation   │
                          └──────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                        DATABASE LAYER (PostgreSQL)                       │
│  ┌────────────────────────────────────────────────────────────────┐    │
│  │  Platform Database (ai_platform)                                │    │
│  │  ┌──────────────────────────────────────────────────────────┐  │    │
│  │  │  Row-Level Security (RLS) Enabled                         │  │    │
│  │  │  SET app.current_workspace = '<workspace_uuid>'                 │  │    │
│  │  └──────────────────────────────────────────────────────────┘  │    │
│  │                                                                 │    │
│  │  Tables:                                                        │    │
│  │  - workspaces (source of truth)                                   │    │
│  │  - users (mirrors Keycloak)                                    │    │
│  │  - agents (workflow definitions)                               │    │
│  │  - agent_executions (execution logs)                           │    │
│  │  - agent_sessions (conversation context)                       │    │
│  │  - workspace_schema_versions (schema history)                     │    │
│  │  - audit_logs (full audit trail)                               │    │
│  └────────────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                        WORKSPACE DATABASES (External)                       │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐                  │
│  │  Workspace A    │  │  Workspace B    │  │  Workspace C    │                  │
│  │  PostgreSQL  │  │  MySQL       │  │  PostgreSQL  │                  │
│  │  (Read-Only) │  │  (Read-Only) │  │  (Read-Only) │                  │
│  └──────────────┘  └──────────────┘  └──────────────┘                  │
└─────────────────────────────────────────────────────────────────────────┘
```

## Data Flow: Agent Creation

```
1. User Input
   "Show me total sales by customer for last month"
        │
        ▼
2. JWT Validation
   - Verify signature
   - Extract workspace_id, user_id, roles
        │
        ▼
3. Set RLS Context
   SET app.current_workspace = '<workspace_uuid>'
        │
        ▼
4. Load Workspace Schema
   - Get schema_metadata from workspaces table
        │
        ▼
5. Intent Extraction (LLM)
   {
     "objective": "Monthly sales by customer",
     "entities": ["sales", "customer"],
     "time_range": "last month"
   }
        │
        ▼
6. Schema Matching
   - Match entities to tables/columns
   - Identify relationships
        │
        ▼
7. SQL Generation (LLM)
   SELECT customer_name, SUM(total_amount)
   FROM orders o
   JOIN customers c ON o.customer_id = c.customer_id
   WHERE order_date >= DATE_TRUNC('month', CURRENT_DATE - INTERVAL '1 month')
   GROUP BY customer_name
        │
        ▼
8. 3-Step Validation
   a. Static SQL Guard
      - No DDL/DML
      - No multi-statement
      - No system tables
   b. EXPLAIN Check
      - Validate syntax
      - Estimate cost
   c. Preview Execution
      - LIMIT 5
      - Read-only transaction
        │
        ▼
9. Generate Explanation (LLM)
   "This query returns the total sales amount for each customer
    during the previous month, grouped by customer name."
        │
        ▼
10. Human Confirmation
    - Show SQL
    - Show explanation
    - Show preview data
        │
        ▼
11. Store Workflow
    - Save to agents table
    - Status: active
    - workflow_definition: {intent, sql, validation, explanation}
```

## Data Flow: Agent Execution

```
1. Execute Agent Request
   POST /api/v1/executions
   { "agent_id": "<uuid>" }
        │
        ▼
2. JWT Validation + RLS
   - Verify token
   - Set workspace context
        │
        ▼
3. Load Agent Workflow
   - Get workflow_definition from agents table
   - Validate agent status = active
        │
        ▼
4. Create Execution Record
   - status: running
   - workspace_id, agent_id, user_id
        │
        ▼
5. Get DB Credentials
   - Decrypt db_config from workspaces table
        │
        ▼
6. Connect to Workspace DB
   - Read-only connection
   - Timeout: 30s
        │
        ▼
7. Execute SQL
   - SET TRANSACTION READ ONLY
   - Apply row limit (10,000)
   - Track execution time
        │
        ▼
8. Generate Output
   {
     "summary": "<explanation>",
     "table_data": { "columns": [...], "rows": [...] },
     "suggested_charts": [...],
     "row_count": 1234,
     "execution_time_ms": 567
   }
        │
        ▼
9. Update Execution Record
   - status: completed
   - row_count, execution_time_ms
   - execution_log: {steps, sql, retries}
        │
        ▼
10. Audit Log
    - Log to audit_logs table
    - workspace_id, user_id, agent_id
    - action, resource_type, details
        │
        ▼
11. Return Results
    - Return JSON response
    - Frontend renders charts
```

## Security Layers

```
┌─────────────────────────────────────────────────────────────┐
│  Layer 1: Network Security                                  │
│  - HTTPS only                                               │
│  - CORS configured                                          │
└─────────────────────────────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│  Layer 2: Authentication                                    │
│  - JWT signature validation                                 │
│  - Token expiration check                                   │
│  - Required claims validation                               │
└─────────────────────────────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│  Layer 3: Authorization                                     │
│  - Role-based access control                                │
│  - Workspace membership validation                             │
│  - User status check                                        │
└─────────────────────────────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│  Layer 4: Workspace Isolation                                  │
│  - Row-Level Security (RLS)                                 │
│  - Workspace context from JWT only                             │
│  - Never trust request body                                 │
└─────────────────────────────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│  Layer 5: Query Security                                    │
│  - Read-only credentials                                    │
│  - Static SQL validation                                    │
│  - EXPLAIN validation                                       │
│  - Timeout enforcement                                      │
│  - Row limit enforcement                                    │
│  - No DDL/DML                                               │
│  - No multi-statement                                       │
│  - No system tables                                         │
└─────────────────────────────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│  Layer 6: Audit & Monitoring                                │
│  - All actions logged                                       │
│  - Execution tracking                                       │
│  - Error logging                                            │
└─────────────────────────────────────────────────────────────┘
```

## Technology Stack

### Backend
- **Framework**: FastAPI 0.109
- **Language**: Python 3.11+
- **Database ORM**: SQLAlchemy 2.0 (async)
- **Database Driver**: asyncpg
- **Authentication**: python-keycloak, python-jose
- **AI**: OpenAI GPT-4
- **Validation**: Pydantic 2.5

### Database
- **Platform DB**: PostgreSQL 15+
- **Features**: Row-Level Security, JSONB, UUID
- **Supported Workspace DBs**: PostgreSQL, MySQL (planned)

### Identity
- **Provider**: Keycloak 23
- **Protocol**: OpenID Connect
- **Token Type**: JWT (RS256)

### Frontend
- **Framework**: React 18
- **Language**: TypeScript 5
- **Build Tool**: Vite 5
- **Auth**: keycloak-js
- **HTTP**: Axios
- **Charts**: Recharts
- **Icons**: Lucide React

### Infrastructure
- **Containerization**: Docker Compose
- **Cache**: Redis 7 (optional)

## Deployment Architecture

```
┌─────────────────────────────────────────────────────────────┐
│  Load Balancer / API Gateway                                │
│  - SSL Termination                                          │
│  - Rate Limiting                                            │
│  - Request Routing                                          │
└─────────────────────────────────────────────────────────────┘
                        │
        ┌───────────────┼───────────────┐
        ▼               ▼               ▼
┌──────────────┐ ┌──────────────┐ ┌──────────────┐
│  Backend     │ │  Backend     │ │  Backend     │
│  Instance 1  │ │  Instance 2  │ │  Instance 3  │
└──────────────┘ └──────────────┘ └──────────────┘
        │               │               │
        └───────────────┼───────────────┘
                        ▼
        ┌───────────────────────────────┐
        │  PostgreSQL (Primary)         │
        │  - Platform Database          │
        │  - RLS Enabled                │
        └───────────────────────────────┘
                        │
                        ▼
        ┌───────────────────────────────┐
        │  PostgreSQL (Replica)         │
        │  - Read Replica               │
        └───────────────────────────────┘
```

## Scalability Considerations

1. **Horizontal Scaling**
   - Stateless backend (can add more instances)
   - Load balancer distributes requests
   - Shared PostgreSQL connection pool

2. **Database Scaling**
   - Read replicas for query execution
   - Connection pooling (asyncpg)
   - Prepared statements

3. **Caching**
   - Redis for session data
   - Schema metadata caching
   - Query result caching (future)

4. **Async Processing**
   - Background job queue (future)
   - Scheduled agent runs (future)
   - Webhook delivery (future)
