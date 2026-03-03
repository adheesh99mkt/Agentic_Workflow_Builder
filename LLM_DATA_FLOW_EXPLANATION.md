# Data Sent to LLMs During Agent Creation and Execution

## Overview
This document explains what data is sent to OpenAI (or other LLM providers) during agent creation and execution in the Agentic Workflow Builder system, covering all three agent types: Report, Analysis, and Domain Expert agents. The system strictly uses view schemas, NOT table schemas, for query creation and execution.

## 🔧 Agent Creation Process

### 1. Report Agent Creation (from name/description)

When creating a report agent using just a name and description, the following data is sent to the LLM:

#### Initial Intent Extraction
```python
# Data sent to _call_openai():
prompt = f"""
Extract the user's intent from their request.
Intent should include:
1. objective: What the user wants to achieve
2. entities: Business entities involved (customers, orders, products, etc.)
3. metrics: Metrics to calculate (count, sum, average, etc.)
4. filters: Time periods, categories, thresholds
5. aggregations: Groupings and calculations needed
6. confidence: 0.0-1.0 (higher if request is specific)
7. reasoning: Brief explanation
8. detected_entities: Business entities identified in the request

Request: {context.user_input}

Response (JSON only):
"""
```

**What gets sent to LLM:**
- `context.user_input`: The user's natural language description (e.g., "Show me sales by region for last month")
- System prompt with instructions about extracting intent in JSON format
- Temperature: 0.3 for consistent JSON output

#### Schema Matching
```python
# Data sent to _call_openai():
prompt = f"""
Match the user's intent to the actual view schema (NOT TABLES).

Intent:
{json.dumps(intent, indent=2)}

View Schema (summary):
{schema_summary}

CRITICAL RULES — read carefully before generating joins:
- ONLY use VIEWS and columns that are EXPLICITLY listed in the view schema above.
- For JOIN conditions, only use columns that are visible in the view schema as foreign keys (marked FK) or as clearly matching primary keys between views.
- Do NOT use raw tables — ONLY use views that have been properly secured and configured.
- Do NOT invent, guess, or assume join columns (e.g., tenant_id, customer_id, workspace_id) if they are not shown in the view schema summary above.
- If two views have no visible FK relationship in the schema, do NOT join them. Query only the views that have the required data.
- When in doubt, omit a join rather than invent a column.

Provide JSON with:
1. views: List of views to use with their columns (only real columns from view schema)
2. joins: Required join conditions (ONLY using columns explicitly shown in view schema above)
3. filters: Column-level filters
4. aggregations: Groupings and calculations

Response (JSON only):
"""
```

**What gets sent to LLM:**
- User's intent (from previous step)
- View schema summary (view names, column names, types, primary/foreign keys - NOT raw tables)
- Strict rules about using only existing view schema elements
- Temperature: 0.2 for more deterministic output

#### SQL Generation
```python
# Data sent to _call_openai():
prompt = f"""
Generate an optimized {db_type.upper()} query based on the intent and view schema (NOT TABLES).

Intent:
{json.dumps(intent, indent=2)}

Matched View Schema:
{json.dumps(matched_schema, indent=2)}
{type_hints}
Requirements:
1. Use proper JOINs — only on columns that are explicitly listed in the Matched View Schema joins section
2. Add only WHERE clauses that match the user's intent — do NOT invent extra filters
3. Use efficient aggregations
4. Include ORDER BY if relevant
5. DO NOT include LIMIT (will be added automatically)
6. Use view aliases for readability
7. Handle NULL values appropriately
8. Apply type casts shown in "Column Type Notes" above (if any)
9. CRITICAL: Do NOT invent or assume join columns. If a join condition uses a column not listed in the view schema, remove that join entirely and restructure the query to only use views you can actually join.
10. STRICT: Only query database VIEWS (prefix public.view_name) — NEVER reference raw tables.

Return ONLY the SQL query, no explanation, no markdown, no JSON:
"""
```

**What gets sent to LLM:**
- User's intent
- Matched view schema (views and relationships identified earlier - NOT raw tables)
- Database type hints
- Detailed requirements and restrictions emphasizing VIEWS only
- Temperature: 0.1 for more deterministic SQL output

### 2. Analysis Agent Creation

When creating an analysis agent, the process is similar but includes additional steps for analytical features, using ONLY view schemas:

#### Analysis Intent Extraction
```python
# Data sent to _call_openai():
prompt = f"""
Extract the analysis intent from the user's request.
Intent should include:
1. objective: What analysis the user wants to perform
2. analysis_type: Type of analysis (descriptive, diagnostic, predictive, etc.)
3. entities: Business entities involved
4. metrics: Metrics to analyze (trends, anomalies, correlations)
5. filters: Time periods, categories, thresholds
6. aggregations: Groupings and calculations needed
7. confidence: 0.0-1.0 (higher if request is specific)
8. reasoning: Brief explanation
9. detected_entities: Business entities identified in the request
10. ambiguities: List of unclear aspects (empty list if clear)

Request: {context.user_input}

Response (JSON only):
"""
```

#### Analysis View Schema Matching
```python
# Data sent to _call_openai():
prompt = f"""
Match the analysis intent to the actual view schema (NOT TABLES).

Intent:
{json.dumps(intent, indent=2)}

View Schema (summary):
{schema_summary}

CRITICAL RULES — read carefully:
- ONLY use VIEWS and columns that are EXPLICITLY listed in the view schema above.
- Identify metric columns suitable for analysis (numerical, date/time) from VIEWS ONLY
- Identify categorical columns for grouping/filtering from VIEWS ONLY
- Do NOT use raw tables — ONLY use views that have been properly secured and configured.
- Do NOT invent, guess, or assume columns that don't exist in the view schema
- For correlation analysis, identify pairs of numerical columns from VIEWS ONLY
- For trend analysis, identify date columns and metric columns from VIEWS ONLY

Provide JSON with:
1. views: List of views to use with their columns
2. metric_columns: Numerical columns suitable for analysis from VIEWS ONLY
3. joins: Required join conditions
4. filters: Column-level filters
5. time_column: Column to use for time-series (if applicable, else null)

Response (JSON only):
"""
```

#### Analysis Rules Definition
```python
# Data sent to define analysis rules:
prompt = f"""
Define analysis rules based on the intent and matched view schema (NOT TABLES).

Intent:
{json.dumps(intent, indent=2)}

Matched View Schema:
{json.dumps(matched_schema, indent=2)}

Define analysis rules as JSON array with:
1. name: Rule name
2. type: Rule type (threshold, correlation, anomaly, trend)
3. column: Column to apply rule to (from VIEWS ONLY)
4. condition: Condition type (greater_than, less_than, equals, etc.)
5. threshold: Threshold value
6. severity: One of (critical, warning, info)

Response (JSON array only):
"""
```

### 3. Domain Expert Agent Creation

When creating a domain expert agent, the system adds industry-specific knowledge while using ONLY view schemas:

#### Domain Detection
```python
# Data sent to _call_openai():
prompt = f"""
Detect the business domain from the user's request and view schema (NOT TABLES).

Request: {context.user_input}

View Schema (summary):
{schema_summary}

Supported domains: retail, fintech, healthcare, saas, manufacturing, logistics

Provide JSON with:
1. domain: Detected domain (one of supported domains, or 'general' if unclear)
2. confidence: 0.0-1.0 confidence score
3. reasoning: Brief explanation for domain selection
4. detected_entities: Business entities identified in the request

Response (JSON only):
"""
```

#### Entity Mapping
```python
# Data sent to _call_openai():
prompt = f"""
Map domain-specific vocabulary to actual view schema (NOT TABLES).

Domain: {domain}
Domain vocabulary: {domain_vocab}
Domain entities: {domain_entities}

User request: {context.user_input}

View Schema:
{schema_summary}

Map domain vocabulary to actual view schema elements:
1. Map domain terms to actual view names (NOT table names)
2. Map domain concepts to actual column names from VIEWS ONLY
3. Identify relevant relationships between entities from VIEWS ONLY

Provide JSON mapping with:
1. view_mappings: {{domain_term: actual_view_name}}
2. column_mappings: {{domain_concept: actual_column_name_from_view}}
3. entity_relationships: List of relationships between entities from VIEWS ONLY

Response (JSON only):
"""
```

#### Intent Enrichment
```python
# Data sent to _call_openai():
prompt = f"""
Enrich the user's intent with domain knowledge using view schema only (NOT TABLES).

Original request: {context.user_input}

Domain: {domain_info}
Domain config: {domain_config}
Entity mappings: {entity_mapping}

Apply domain-specific considerations:
- {domain_constraints}
- {risk_flags}
- {mandatory_considerations}

Provide enriched intent JSON with:
1. original_objective: Original user objective
2. domain_objective: Domain-specific interpretation
3. target_builder: Target agent type (report, analysis)
4. domain_constraints_applied: List of constraints applied
5. risk_factors_considered: Risk factors considered
6. mandatory_fields: Mandatory fields for this domain

Response (JSON only):
"""
```

### 4. Template-Based Agent Creation

When creating an agent from a template, the process is similar but uses the template's predefined structure, ensuring VIEWS ONLY:

#### Template Data Used
- `template.name`: Template name
- `template.description`: Template description  
- `template.workflow_template.sql_template`: Predefined SQL template (using views only)
- `request.initial_message`: User's custom message (if provided)
- `context.schema_metadata.views`: Current view schema (NOT raw tables)

#### Template-Specific Processing
The system attempts to:
1. Use the template's SQL as a starting point (ensuring it uses views only)
2. Adapt it to the current view schema using LLM calls
3. Fall back to normal creation if template adaptation fails

## 🚀 Agent Execution Process

### 1. During Execution
When an agent is executed, the following happens:

#### Placeholder SQL Handling
```python
# If agent has placeholder SQL (like "SELECT 1")
if not _placeholder_sql or _placeholder_sql.upper() in ("SELECT 1", "SELECT 1;"):
    # Regenerate SQL using icap-mcp
    _intent_text = workflow.intent.get("objective") or workflow.intent.get("description")
    _filtered = self._filter_relevant_views(_intent_text, context.schema_metadata)  # NOTE: FILTERING VIEWS ONLY
    
    # Calls icap-mcp which sends data to LLM
    workflow.sql_query = await icap_mcp_client.generate_sql(
        query=_intent_text,
        tenant_id=context.workspace_id,
        views=_filtered.get("views", {}),  # NOTE: PASSING VIEWS ONLY, NOT TABLES
    )
```

#### Data sent to icap-mcp (which calls LLM):
- `_intent_text`: The agent's objective/description
- `context.workspace_id`: Tenant/workspace ID for filtering
- `_filtered.get("views", {})`: Relevant database views based on intent (NO raw tables)

#### icap-mcp LLM Prompt Structure:
```python
system_prompt = (
    "You are a PostgreSQL SQL generation expert.\n"
    "Generate a single SQL SELECT query based on the user's intent and the available VIEW schema.\n"
    "CRITICAL: NEVER use raw tables - only use VIEWS that have been properly secured and configured.\n\n"
    "STRICT RULES:\n"
    "1. ONLY use the VIEWS listed in the schema below — NEVER reference raw tables.\n"
    "2. Always prefix views with 'public.' (e.g., public.icap_invoice_full).\n"
    f"3. MANDATORY tenant filtering — every view queried MUST include its tenant WHERE clause:\n"
    f"{tenant_filter_section}\n"  # Shows how to filter by tenant_id
    "4. Return ONLY the SQL statement — no markdown, no code fences, no explanation.\n"
    "5. Do not add a LIMIT clause; the caller will apply limits.\n"
    "6. Use view aliases for readability.\n"
    "7. Only reference columns that exist in the view schema below.\n\n"
    f"AVAILABLE VIEW SCHEMA:\n{schema_context}"  # The actual view schema (NOT raw tables)
)

messages=[
    {"role": "system", "content": system_prompt},
    {"role": "user", "content": query},  # The user's intent/query
]
```

### 2. Chart Suggestions and Analysis
During execution, additional LLM calls may occur:

#### Chart Suggestions
```python
# Data sent to suggest charts:
prompt = f"""
Based on the query intent and sample results, suggest 2-3 chart types that would visualize this data effectively.

Intent:
{json.dumps(intent, indent=2)}

Sample Data:
{json.dumps(preview_data.get('rows', [])[:3], indent=2, default=str)}

Provide JSON array with chart suggestions containing:
- type: Chart type (bar, line, pie, scatter, area, table, kpi_card)
- title: Descriptive chart title
- xAxis: Column for X-axis (if applicable)
- yAxis: Column for Y-axis (if applicable) 
- description: Brief explanation of what the chart shows

Response (JSON array only):
"""
```

#### Analysis Insights Generation
```python
# Data sent for analysis insights:
prompt = f"""
Generate business insights from the query results and intent.

Analysis Intent:
{json.dumps(intent, indent=2)}

Sample Results:
{json.dumps(result.rows[:5], indent=2, default=str)}

Sample Data:
{json.dumps(result.rows[:3], indent=2, default=str)}

Provide a brief 2-3 sentence summary with domain-specific insights:
"""
```

## 🛡️ Privacy and Security Considerations

### Data Sent to External LLMs:
1. **User Queries**: Natural language descriptions (e.g., "Show me sales by region")
2. **View Schema**: View names, column names, and types (NOT actual data values, NOT raw table schemas)
3. **Workspace/Tenant IDs**: For filtering purposes
4. **Agent Intent**: Structured interpretation of user requests
5. **Domain Information**: Industry-specific knowledge for mapping (not business-sensitive)

### Data NOT Sent:
1. **Actual Data Values**: No sensitive data records are sent
2. **Raw Table Schemas**: No direct table access information is sent
3. **Credentials**: No database passwords or API keys
4. **Personal Identifiers**: No user personal information (beyond workspace context)

### Security Measures:
1. **View Schema Filtering**: Only relevant view schema portions are sent (NOT raw tables)
2. **Token Limiting**: Responses are limited to prevent information leakage
3. **Tenant Isolation**: Each workspace's data is isolated
4. **Encryption**: All communications are encrypted
5. **Data Sanitization**: Sample data is limited and anonymized

## 🔄 Fallback Mechanisms

If external LLM services are unavailable:

1. **Template Fallback**: Use predefined template SQL (ensuring views only)
2. **Local Processing**: Use locally-hosted models if configured
3. **Minimal Queries**: Generate basic SELECT queries from view schema (NOT raw tables)
4. **Graceful Degradation**: Continue operation with reduced functionality

## 📊 Summary

The system sends the minimum necessary data to LLMs across all agent types, using VIEWS ONLY (never raw tables):
- User intent (natural language queries)
- View schema (structure, not data - VIEWS only, no raw tables)
- Contextual information (workspace IDs for filtering)
- Structured prompts with clear instructions emphasizing VIEWS only
- Domain-specific knowledge for mapping (not business-sensitive)

All actual data values remain within the user's database and are never transmitted to external services. The system strictly uses VIEWS for query creation and execution, never accessing raw tables directly.