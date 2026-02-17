# Implementation Plan - Missing Features

## Status: Ready to Implement

This document outlines the remaining features to implement based on the architecture review.

---

## 1. ✅ DB Credentials Encryption (COMPLETED)

**File Created:** `backend/services/encryption.py`

**Implementation:**
- Uses Fernet (symmetric encryption) from cryptography library
- Encrypts/decrypts database credentials before storage
- Supports key rotation

**Next Steps:**
1. Update `api/workspaces.py` to encrypt `db_config` before saving
2. Update all places that read `db_config` to decrypt it
3. Files to modify:
   - `api/workspaces.py` - lines 82-83, 189-190
   - `adapters/postgres.py` - when reading db_config
   - `agents/report_agent.py` - when reading db_config

**Code Pattern:**
```python
from services.encryption import encrypt_credentials, decrypt_credentials

# When creating/updating workspace:
encrypted_config = encrypt_credentials(workspace_data.db_config)
new_workspace.db_config = {"encrypted": encrypted_config}

# When reading workspace config:
if "encrypted" in workspace.db_config:
    db_config = decrypt_credentials(workspace.db_config["encrypted"])
else:
    db_config = workspace.db_config  # Legacy unencrypted
```

---

## 2. ⚠️ MySQL Adapter (STUB - Needs Implementation)

**File:** `backend/adapters/mysql.py`

**Current Status:** Stub with TODO markers

**Implementation Required:**
```python
import aiomysql
from adapters.base import DBReader, QueryResult
from typing import Dict, Any, List
import logging

logger = logging.getLogger(__name__)


class MySQLReader(DBReader):
    """MySQL database reader with security validation"""
    
    def __init__(self, db_config: Dict[str, Any]):
        super().__init__(db_type="mysql")
        self.config = db_config
        self.pool = None
    
    async def connect(self):
        """Create connection pool"""
        self.pool = await aiomysql.create_pool(
            host=self.config["host"],
            port=self.config.get("port", 3306),
            user=self.config["username"],
            password=self.config["password"],
            db=self.config["database"],
            minsize=1,
            maxsize=5,
            autocommit=False
        )
    
    async def disconnect(self):
        """Close connection pool"""
        if self.pool:
            self.pool.close()
            await self.pool.wait_closed()
    
    async def execute_query(
        self,
        sql: str,
        timeout_seconds: int = 30,
        max_rows: int = 10000
    ) -> QueryResult:
        """Execute read-only query with safety checks"""
        
        # Validate SQL
        self.validate_sql(sql)
        
        async with self.pool.acquire() as conn:
            async with conn.cursor(aiomysql.DictCursor) as cursor:
                # Set read-only
                await cursor.execute("SET SESSION TRANSACTION READ ONLY")
                
                # Set timeout
                await cursor.execute(f"SET SESSION max_execution_time = {timeout_seconds * 1000}")
                
                # Execute query with limit
                limited_sql = f"{sql.rstrip(';')} LIMIT {max_rows}"
                await cursor.execute(limited_sql)
                
                # Fetch results
                rows = await cursor.fetchall()
                
                # Get column names
                columns = [desc[0] for desc in cursor.description] if cursor.description else []
                
                return QueryResult(
                    columns=columns,
                    rows=rows,
                    row_count=len(rows)
                )
    
    async def explain_query(self, sql: str) -> Dict[str, Any]:
        """Get query execution plan"""
        async with self.pool.acquire() as conn:
            async with conn.cursor(aiomysql.DictCursor) as cursor:
                await cursor.execute(f"EXPLAIN {sql}")
                result = await cursor.fetchone()
                return result or {}
```

**Dependencies to Add:**
```
aiomysql==0.2.0
```

---

## 3. ⚠️ Analysis Agent Engine (STUB - Needs Basic Implementation)

**File:** `backend/agents/analysis_agent.py`

**Current Status:** Stub with TODO markers

**Basic Implementation Plan:**

```python
from agents.base import AgentEngine, AgentContext, AgentWorkflow, AgentExecutionResult
from adapters.base import DBReader
from typing import Dict, Any
import logging

logger = logging.getLogger(__name__)


class AnalysisAgentEngine(AgentEngine):
    """
    Analysis Agent Engine - Basic Implementation
    Performs rule-based analysis on query results
    """
    
    def __init__(self):
        super().__init__(engine_type="analysis", version="1.0")
    
    async def create_agent(self, context: AgentContext) -> AgentWorkflow:
        """
        Create analysis agent through AI-guided workflow
        
        Steps:
        1. Extract intent (what to analyze)
        2. Generate SQL query (similar to report agent)
        3. Define analysis rules
        4. Store workflow
        """
        # For now, use similar logic to report agent
        # but add analysis rules
        
        intent = await self._extract_intent(context.user_input)
        sql_query = await self._generate_sql(intent, context.schema_metadata)
        
        # Define simple analysis rules
        rules = {
            "thresholds": {
                "high_value": 10000,  # Example threshold
                "low_value": 100
            },
            "checks": [
                "Check for values above threshold",
                "Check for null values",
                "Check for duplicates"
            ]
        }
        
        return AgentWorkflow(
            intent=intent,
            sql_query=sql_query,
            validation_steps=["static_guard", "explain", "preview"],
            explanation=f"Analysis agent for: {context.user_input}",
            metadata={"rules": rules}
        )
    
    async def execute_agent(
        self,
        workflow: AgentWorkflow,
        context: AgentContext
    ) -> AgentExecutionResult:
        """
        Execute analysis agent
        
        Steps:
        1. Execute SQL query
        2. Apply analysis rules
        3. Generate insights
        4. Return results with analysis
        """
        try:
            # Execute query (similar to report agent)
            # ... query execution code ...
            
            # Apply analysis rules
            rules = workflow.metadata.get("rules", {})
            analysis_results = self._apply_rules(query_results, rules)
            
            return AgentExecutionResult(
                success=True,
                workflow=workflow,
                data={
                    "query_results": query_results,
                    "analysis": analysis_results,
                    "insights": self._generate_insights(analysis_results)
                },
                execution_log={"status": "completed"}
            )
            
        except Exception as e:
            logger.error(f"Analysis execution failed: {e}")
            return AgentExecutionResult(
                success=False,
                workflow=workflow,
                error=str(e),
                execution_log={"status": "failed", "error": str(e)}
            )
    
    def _apply_rules(self, data: List[Dict], rules: Dict) -> Dict:
        """Apply analysis rules to data"""
        thresholds = rules.get("thresholds", {})
        
        results = {
            "high_values": [],
            "low_values": [],
            "null_count": 0,
            "total_rows": len(data)
        }
        
        for row in data:
            for key, value in row.items():
                if value is None:
                    results["null_count"] += 1
                elif isinstance(value, (int, float)):
                    if value > thresholds.get("high_value", float('inf')):
                        results["high_values"].append({key: value})
                    elif value < thresholds.get("low_value", 0):
                        results["low_values"].append({key: value})
        
        return results
    
    def _generate_insights(self, analysis: Dict) -> List[str]:
        """Generate human-readable insights"""
        insights = []
        
        if analysis["high_values"]:
            insights.append(f"Found {len(analysis['high_values'])} high values")
        
        if analysis["low_values"]:
            insights.append(f"Found {len(analysis['low_values'])} low values")
        
        if analysis["null_count"] > 0:
            insights.append(f"Found {analysis['null_count']} null values")
        
        return insights
```

---

## 4. ❌ Frontend UI (NOT STARTED - Major Work)

**Note:** OpenAI does not provide a UI SDK bundle. We need to build custom React components.

**Recommended Approach:**

### Option A: Build Custom UI (Recommended)
Use modern React component libraries:
- **shadcn/ui** - Beautiful, accessible components
- **Tailwind CSS** - Utility-first CSS
- **Recharts** - Charts and visualizations
- **React Hook Form** - Form handling
- **TanStack Query** - Data fetching

### Option B: Use Admin Template
- **React Admin** - Full-featured admin framework
- **Ant Design Pro** - Enterprise UI solution
- **Material-UI** - Google's Material Design

### Minimal Implementation Plan:

**Priority Pages:**
1. Login (Keycloak integration)
2. Dashboard (list agents, executions)
3. Agent Creation Wizard
4. Execution Results Viewer

**File Structure:**
```
frontend/
├── src/
│   ├── components/
│   │   ├── Auth/
│   │   │   └── KeycloakProvider.tsx
│   │   ├── Layout/
│   │   │   ├── Header.tsx
│   │   │   ├── Sidebar.tsx
│   │   │   └── MainLayout.tsx
│   │   ├── Agents/
│   │   │   ├── AgentList.tsx
│   │   │   ├── AgentCard.tsx
│   │   │   └── CreateAgentWizard.tsx
│   │   └── Executions/
│   │       ├── ExecutionList.tsx
│   │       └── ResultsViewer.tsx
│   ├── pages/
│   │   ├── Login.tsx
│   │   ├── Dashboard.tsx
│   │   ├── Agents.tsx
│   │   └── Executions.tsx
│   ├── services/
│   │   └── api.ts
│   ├── hooks/
│   │   └── useAuth.ts
│   ├── App.tsx
│   └── main.tsx
└── package.json
```

---

## 5. Additional Features (Lower Priority)

### Rate Limiting
**File:** `backend/middleware/rate_limit.py`
**Library:** `slowapi`

### Caching
**File:** `backend/services/cache.py`
**Library:** `aioredis`

### Metrics
**File:** `backend/middleware/metrics.py`
**Library:** `prometheus-client`

### Scheduled Runs
**File:** `backend/services/scheduler.py`
**Library:** `apscheduler`

---

## Implementation Order (Recommended)

1. ✅ **DB Encryption** - Critical security (1-2 hours)
2. ✅ **MySQL Adapter** - Expand database support (2-3 hours)
3. ⚠️ **Analysis Agent** - Basic functionality (3-4 hours)
4. ❌ **Frontend UI** - User interface (2-3 days)
5. ⚠️ **Rate Limiting** - API protection (1-2 hours)
6. ⚠️ **Unit Tests** - Quality assurance (1-2 days)

---

## Files to Modify for Encryption Integration

1. `backend/api/workspaces.py`
   - Line 82-83: Encrypt on create
   - Line 189-190: Encrypt on update

2. `backend/adapters/postgres.py`
   - Decrypt db_config before connecting

3. `backend/agents/report_agent.py`
   - Decrypt db_config before execution

4. `backend/api/executions.py`
   - Decrypt db_config before execution

---

## Testing Checklist

After implementing each feature:

- [ ] DB Encryption
  - [ ] Create workspace with encrypted config
  - [ ] Update workspace config
  - [ ] Execute agent (decrypt works)
  - [ ] Verify encrypted data in database

- [ ] MySQL Adapter
  - [ ] Connect to MySQL database
  - [ ] Execute SELECT query
  - [ ] Verify read-only mode
  - [ ] Test timeout enforcement

- [ ] Analysis Agent
  - [ ] Create analysis agent
  - [ ] Execute analysis
  - [ ] Verify insights generated
  - [ ] Check rule application

- [ ] Frontend UI
  - [ ] Login with Keycloak
  - [ ] View dashboard
  - [ ] Create agent
  - [ ] View execution results

---

**Status:** Implementation guide ready
**Next Action:** Begin with DB encryption integration
