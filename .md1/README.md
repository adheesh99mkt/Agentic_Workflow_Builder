# AI Platform - Enterprise Multi-Workspace Agentic Workflow Builder

## 🎯 Overview

Enterprise-grade multi-workspace AI platform with:
- **PostgreSQL RLS** for workspace isolation
- **Keycloak** for identity management
- **Plugin-based agent engines** (Report, Analysis)
- **Schema-driven query generation** from CSV
- **Sandboxed SQL execution**
- **Full audit logging**

## 🏗️ Architecture

### Core Principles
1. PostgreSQL = source of truth for workspaces
2. Keycloak = identity provider only
3. Workspace isolation enforced at DB level (RLS)
4. AI is a reasoning engine, not system controller
5. Agent engines are plugins
6. Schema CSV is authoritative metadata
7. All SQL execution is sandboxed
8. Human confirmation required before storing workflow
9. Everything is auditable
10. Architecture allows removing any agent engine safely

### Components
- **Backend API**: FastAPI with async support
- **Database**: PostgreSQL 15+ with RLS
- **Identity**: Keycloak 23+
- **Agent Engines**: Pluggable Python modules
- **Frontend**: React + TypeScript
- **Deployment**: Docker Compose

## 🚀 Quick Start

```bash
# 1. Clone and setup
cd Agentic_Workflow_Builder

# 2. Start infrastructure
docker-compose up -d

# 3. Initialize database
python scripts/init_db.py

# 4. Setup Keycloak
python scripts/setup_keycloak.py

# 5. Start backend
cd backend
uvicorn main:app --reload

# 6. Start frontend
cd frontend
npm install && npm run dev
```

## 📁 Project Structure

```
.
├── backend/
│   ├── main.py                 # FastAPI app
│   ├── config.py               # Configuration
│   ├── middleware/             # JWT, RLS, logging
│   ├── models/                 # SQLAlchemy models
│   ├── services/               # Business logic
│   ├── agents/                 # Agent engines
│   │   ├── base.py            # Plugin interface
│   │   ├── report/            # Report agent
│   │   └── analysis/          # Analysis agent
│   ├── adapters/              # DB adapters
│   │   ├── base.py
│   │   ├── postgres.py
│   │   └── mysql.py
│   └── api/                   # Route handlers
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   └── services/
├── database/
│   ├── migrations/
│   └── init.sql
├── scripts/
│   ├── init_db.py
│   └── setup_keycloak.py
├── docker-compose.yml
└── schema_template_v1.csv
```

## 🔐 Security

- JWT validation on every request
- Row-Level Security (RLS) enforcement
- Encrypted DB credentials in vault
- Read-only DB connections for queries
- Query timeout & row limits
- No DDL/multi-statement execution
- Strict CSV validation
- Structured LLM outputs only

## 📊 Agent Engines

### Report Agent
1. Intent extraction
2. Clarification loop (max 2-3 rounds)
3. Schema matching
4. SQL generation
5. 3-step validation
6. Natural language explanation
7. Preview (LIMIT 5)
8. Human confirmation
9. Store workflow

### Analysis Agent
Same pipeline + rule evaluation, anomaly detection, risk scoring

## 🎛️ Control Plane

- Dashboard
- User management
- Agent management
- Usage logs
- DB settings
- Schema upload
- API keys (future)
- Billing (future)

## 📈 Observability

All executions log:
- Intent JSON
- SQL generated
- Retry attempts
- Errors
- Execution time
- Row count
- User/Agent IDs

## 🔮 Future Ready

- API gateway
- Public API with keys
- Scheduled runs
- Webhooks
- Billing quotas
- More agent engines
- Multi-region scaling
