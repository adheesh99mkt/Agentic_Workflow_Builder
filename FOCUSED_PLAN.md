# 🎯 FOCUSED IMPLEMENTATION PLAN - CORE VISION

## 🧠 APPLICATION VISION

**AI Platform for Multi-Tenant Agentic Workflow Builder**

**Core Purpose:**
- Tenants upload their database schema (CSV)
- Users create AI agents through natural conversation
- Agents generate SQL queries and analyze data
- Users can clone templates and customize them
- Everything is secure, isolated, and auditable

---

## ✅ WHAT TO IMPLEMENT NOW (PRIORITY ORDER)

### 1. 🗄️ Schema Management System (CRITICAL)
**Why:** Without this, agents can't understand tenant databases properly

**Implementation:**
- ✅ CSV template download endpoint
- ✅ Strict CSV validation (header, FK, JSON structure, duplicates, PK)
- ✅ Schema normalization to structured JSON
- ✅ Schema versioning with `tenant_schema_versions` table
- ✅ Schema upload API enhancement

**Files to Create/Modify:**
- `backend/services/schema_validator.py` (enhance)
- `backend/api/schema.py` (enhance)
- `database/migrations/add_schema_versions.sql`

**Estimated Time:** 1-2 days

---

### 2. 🤖 Enhanced Agent Creation Pipeline (CRITICAL)
**Why:** This is the core user experience - creating agents through conversation

**Implementation:**
- ✅ Multi-round clarification loop (2-3 rounds)
- ✅ Confidence scoring for intent extraction
- ✅ Intelligent schema matching with AI
- ✅ 3-step validation (static SQL guard, EXPLAIN, preview 5 rows)
- ✅ Human confirmation before storing workflow
- ✅ Retry logic with error feedback (max 3 attempts)
- ✅ Natural language explanations
- ✅ Chart suggestions

**Files to Enhance:**
- `backend/agents/report_agent.py` (already enhanced, verify completeness)
- `backend/agents/analysis_agent.py` (already enhanced, verify completeness)

**Estimated Time:** Already mostly done, need verification

---

### 3. 📚 Organization-Specific Templates (HIGH PRIORITY)
**Why:** Users need ready-made templates for their industry

**Implementation:**
- ✅ Create 55 templates (11 industries × 5 templates each)
  - Retail / E-commerce (5)
  - Fintech / Banking (5)
  - SaaS (5)
  - Healthcare (5)
  - Manufacturing (5)
  - Logistics (5)
  - Education (5)
  - Real Estate (5)
  - Insurance (5)
  - Hospitality (5)
  - Enterprise Corporate (5)

**Template Structure:**
```json
{
  "id": "unique_id",
  "name": "Display Name",
  "description": "What it does",
  "engine_type": "report | analysis",
  "category": "Category",
  "organization_type": "Industry",
  "tags": ["tag1", "tag2"],
  "workflow_template": {
    "intent": {
      "objective": "Business objective",
      "business_entities": ["entity1", "entity2"],
      "metrics": ["metric1", "metric2"],
      "analysis_type": "type"
    },
    "explanation": "Why this matters"
  },
  "required_tables": ["table1", "table2"],
  "required_columns": ["col1", "col2"]
}
```

**Files to Create:**
- `backend/templates/organization_templates.json` (started, complete all 55)

**Estimated Time:** 1-2 days

---

### 4. 🔄 Template Cloning & Customization (HIGH PRIORITY)
**Why:** Users need to clone templates and customize them through conversation

**Implementation:**
- ✅ Template cloning API endpoint
- ✅ Agent sessions for conversational refinement
- ✅ `agent_sessions` table for context tracking
- ✅ Conversational customization workflow

**Workflow:**
1. User browses templates (filtered by organization type)
2. User clones a template → creates a draft agent
3. User chats with the agent to refine it
4. Agent updates SQL query based on conversation
5. User confirms → agent is saved

**Files to Create/Modify:**
- `backend/api/templates.py` (enhance with clone endpoint)
- `backend/api/agents.py` (add session-based refinement)
- `database/migrations/add_agent_sessions.sql`

**Estimated Time:** 1-2 days

---

### 5. 📊 Visualization & Output Enhancement (MEDIUM PRIORITY)
**Why:** Users need to see results beautifully

**Implementation:**
- ✅ Enhanced chart suggestions (not just basic types)
- ✅ CSV download endpoint
- ✅ Better summary generation
- ⚠️ VisualizationPlannerAgent (optional, can be simple)

**Files to Enhance:**
- `backend/agents/report_agent.py` (chart suggestions)
- `backend/api/executions.py` (CSV download)

**Estimated Time:** 1 day

---

### 6. 🎨 Frontend UI (HIGH PRIORITY)
**Why:** Users need a beautiful interface

**Recommendation:** Use `@openai/apps-sdk-ui`

**Pages to Build:**
1. **Login** - Keycloak integration
2. **Dashboard** - Overview of agents and executions
3. **Templates Gallery** - Browse by organization type
4. **Agent Creation Wizard** - Multi-step wizard
5. **Agent Chat** - Conversational refinement
6. **Execution Results** - Beautiful data display with charts
7. **Schema Upload** - CSV upload interface

**Files to Create:**
- `frontend/src/pages/*.tsx`
- `frontend/src/components/**/*.tsx`
- `frontend/src/services/api.ts`
- `frontend/src/hooks/*.ts`

**Estimated Time:** 5-7 days

---

### 7. 🧪 Testing (MEDIUM PRIORITY)
**Why:** Ensure quality and catch bugs

**Implementation:**
- ✅ Unit tests for critical services
- ✅ Integration tests for API endpoints
- ✅ E2E tests for key workflows

**Files to Create:**
- `backend/tests/test_schema_validator.py`
- `backend/tests/test_agents.py`
- `backend/tests/test_api.py`

**Estimated Time:** 2-3 days

---

## ❌ WHAT NOT TO IMPLEMENT NOW

- ❌ Keycloak tenant groups (not needed now)
- ❌ Group attribute mapper (not needed now)
- ❌ Rate limiting (not needed now)
- ❌ API keys (not needed now)
- ❌ Billing integration (future)
- ❌ Webhooks (future)
- ❌ Scheduled runs (future)

---

## 📅 IMPLEMENTATION TIMELINE

**Week 1:**
- Day 1-2: Schema Management System
- Day 3-4: Organization Templates (all 55)
- Day 5: Template Cloning API

**Week 2:**
- Day 1-2: Agent Sessions & Conversational Refinement
- Day 3: Visualization Enhancements
- Day 4-5: Verify Agent Pipelines

**Week 3-4:**
- Frontend UI (5-7 days)

**Week 5:**
- Testing & Bug Fixes

**Total:** 4-5 weeks to production-ready

---

## 🚀 STARTING NOW

I will implement in this exact order:

1. ✅ **Missing Database Tables** (agent_sessions, tenant_schema_versions)
2. ✅ **Schema Management System** (CSV validation, versioning)
3. ✅ **Complete 55 Organization Templates**
4. ✅ **Template Cloning API**
5. ✅ **Agent Sessions for Conversational Refinement**
6. ✅ **Visualization Enhancements**
7. ⚠️ **Frontend UI** (recommend @openai/apps-sdk-ui)

---

**Let me start with #1: Missing Database Tables**

Should I proceed?
