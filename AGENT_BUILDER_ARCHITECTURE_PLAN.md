# Agentic AI Builder Architecture Plan

## Overview
This document outlines the comprehensive plan for implementing the agentic AI builder system with three specialized agent builders (Report, Analysis, Domain Expert) that work with customer databases via MCP integration.

## System Architecture

### Core Components:
- **Agentic Workflow Builder Backend**: Main orchestrator with native DB
- **Customer Databases**: External databases configured by customers
- **postgres-mcp Server**: PostgreSQL MCP server for managing customer DB access (icap-postgres-mcp)
- **Custom MCP Client**: Agent Builder MCP client created in backend (NOT using icap-mcp client)
- **Agent Builders**: Report, Analysis, Domain Expert builders
- **Agent Services**: 9 specialized services for agent creation and execution

## Database Architecture

### Native DB Schema (PostgreSQL):

The system already has these existing tables in the database:

**Existing Agents Table** (from models/db_class.py) - More Recent Definition:
```python
class Agent(Base):
    __tablename__ = "agents"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    workspace_id = Column(UUID(as_uuid=True), ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False)
    builder_id = Column(UUID(as_uuid=True), ForeignKey("builders.id", ondelete="SET NULL"))  # References the builder used to create this agent
    template_id = Column(UUID(as_uuid=True), ForeignKey("templates.id", ondelete="SET NULL"))  # References the template used
    engine_type = Column(String(50), nullable=False)  # 'report', 'analysis', 'domain'
    engine_version = Column(String(20), nullable=False, default="1.0")
    name = Column(String(255), nullable=False)
    description = Column(Text)
    agent_spec_json = Column(JSONB)  # Full agent specification (semantic bindings, execution strategy, etc.)
    workflow_definition = Column(JSONB, nullable=False)  # Complete workflow graph definition
    status = Column(Enum(AgentStatus, name='agent_status_enum'), nullable=False, default=AgentStatus.draft)
    version = Column(Integer, default=1)
    mcp_memory_id = Column(Text)  # MCP memory identifier for cross-session learning
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
```

**Note**: There appears to be a discrepancy between the docker/init.sql file (which defines a simpler agents table) and the models/db_class.py (which defines a more comprehensive agents table). The models/db_class.py likely represents the more current and accurate schema, as it includes additional fields like `builder_id`, `template_id`, `engine_version`, `agent_spec_json`, `workflow_definition`, and `mcp_memory_id` that are critical to the agent builder functionality.

**Existing Builders Table** (from models/db_class.py):
```python
class Builder(Base):
    __tablename__ = "builders"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(100), nullable=False)
    type = Column(Enum(BuilderType, name='builder_type_enum'), nullable=False)  # report, analyst, domain
    version = Column(String(20), nullable=False, default="1.0")
    status = Column(String(50), nullable=False, default="active")
    description = Column(Text)
    config_json = Column(JSONB, server_default='{}')
    capabilities = Column(JSONB, server_default='[]')  # List of capability strings
```

**Existing Schema-Related Tables** (from models/db_class.py):
- `workspace_data_sources` - Store customer database connection configurations
- `schema_snapshots` - Versioned snapshots of database schemas
- `schema_entities` - Semantic entity representations of tables
- `schema_attributes` - Semantic attribute representations of columns
- `schema_relationships` - Inferred or explicit relationships between entities
- `schema_overrides` - Manual corrections to inferred schema intelligence
- `workspace_schema_versions` - Schema upload version history

**Additional Related Tables**:
- `agent_sessions` - Conversational agent creation/refinement sessions
- `agent_executions` - Agent execution history with full telemetry
- `agent_versions` - Immutable agent version snapshots
- `execution_plans` - Generated execution plans from builders
- `execution_steps` - Individual steps within execution plans

**Note**: The existing system already has comprehensive schema management functionality, including semantic schema processing, relationship inference, and schema versioning. The agent builder system will leverage these existing capabilities rather than creating new tables.

The agent builder will primarily utilize:
1. The existing `agents` table with `workflow_definition` JSONB field for storing the complete agent workflow
2. The existing `builders` table to track which builder type was used (report, analysis, domain_expert)
3. Existing schema tables for view/schema metadata and semantic intelligence
4. The workspace-based multi-tenancy system for customer isolation
5. The existing MCP integration layer with `mcp_memory_id` for cross-session learning
6. The `agent_sessions` table for conversational agent creation flows
7. The `execution_plans` and `execution_steps` tables for execution orchestration

## Agent Builder Implementation

### A. Report Agent Builder
```python
class ReportAgentBuilder:
    def __init__(self, db_connection):
        self.db = db_connection
        self.builder_prompt = """
        You are a Report Agent Creator. Your purpose is to create agents that generate business reports.
        These agents should:
        - Focus on data aggregation and summarization
        - Create structured reports with KPIs and metrics
        - Emphasize visualization-ready data
        - Prioritize readability and business value
        - Generate formatted reports (tables, charts)
        """
    
    def create_agent(self, user_input):
        # Enhanced workflow with agent services
        agent_service = AgentBuilderService(self.db)
        return agent_service.create_agent(user_input)
```

### B. Analysis Agent Builder
```python
class AnalysisAgentBuilder:
    def __init__(self, db_connection):
        self.db = db_connection
        self.builder_prompt = """
        You are an Analysis Agent Creator. Your purpose is to create agents that perform data analysis.
        These agents should:
        - Focus on pattern recognition and trend analysis
        - Identify correlations and anomalies
        - Perform statistical analysis
        - Generate insights and predictions
        - Highlight actionable findings
        """
```

### C. Domain Expert Agent Builder
```python
class DomainExpertAgentBuilder:
    def __init__(self, db_connection):
        self.db = db_connection
        self.builder_prompt = """
        You are a Domain Expert Agent Creator. Your purpose is to create agents that apply domain knowledge.
        These agents should:
        - Apply industry-specific rules and logic
        - Handle domain-specific workflows
        - Incorporate business rules and compliance
        - Make context-aware decisions
        - Validate outputs against domain constraints
        """
```

## Agent Services Implementation

### A. Semantic Word Picker Service
```python
class SemanticWordPickerService:
    def extract_keywords(self, user_prompt):
        """
        Extract main keywords and concepts from user prompt
        """
        # Implementation to identify key terms, entities, business concepts
        return {
            'keywords': [],
            'entities': [],
            'business_concepts': []
        }
```

### B. DB View Picker Service
```python
class DBViewPickerService:
    def find_relevant_views(self, keywords, workspace_id):
        """
        Find relevant database views based on extracted keywords
        Uses existing schema intelligence from database (schema_entities, schema_attributes, schema_relationships, schema_snapshots)
        Leverages semantic labels and confidence scores to identify the most relevant views
        """
        # Query existing schema tables to find matching views
        # Use semantic labels and canonical roles to match keywords
        # Consider relationship types and confidence scores
        # Return view names, their schemas, and relevant relationships
        return {
            'selected_views': [],
            'schemas': {},
            'relationships': {},
            'confidence_scores': {}
        }
```

### C. User Prompt Enhancer Service
```python
class UserPromptEnhancerService:
    def enhance_prompt(self, original_prompt, view_schemas):
        """
        Enhance user prompt with technical details about views and joins
        Uses semantic labels and relationships from schema intelligence to create more meaningful prompts
        """
        # Combine original prompt with view schema information
        # Add join instructions based on schema_relationships
        # Include semantic column names and business meanings
        # Reference canonical entity roles for better understanding
        return enhanced_prompt
```

### D. Query Validator and Evaluator Service
```python
class QueryValidatorEvaluatorService:
    def validate_query(self, query, customer_db_config):
        """
        Validate query safety and test execution
        """
        # Test query with LIMIT 1
        # Check for data loss risks
        # Validate security constraints
        return {
            'is_valid': True/False,
            'issues': [],
            'risk_level': 'low/medium/high'
        }
```

### E. Execute Agent Query Service
```python
class ExecuteAgentQueryService:
    def execute_query(self, query, workspace_id):
        """
        Execute agent query with data filtering
        Uses existing workspace-based customer DB configuration and schema intelligence
        """
        # Use custom MCP client to execute query via postgres-mcp server
        # Get customer DB config from workspace
        # Filter out UUIDs, JSONB, non-human-friendly columns using schema_attributes metadata
        # Use semantic labels and data roles to identify business-friendly columns
        # Apply data role filters (exclude identifiers, keep measures/dimensions)
        # Limit to 10 rows maximum
        return filtered_results
```

### F. Table Representation Creator
```python
class TableRepresentationCreator:
    def create_table_data(self, query_results, view_schema):
        """
        Create business-friendly table representation
        Uses schema intelligence to identify human-friendly columns
        """
        # Remove UUID, JSONB, non-human-friendly columns using schema_attributes metadata
        # Use semantic labels and data roles to identify business-meaningful columns
        # Apply filters based on data_role (identifier, measure, dimension, etc.)
        # Format data for display with business-friendly column names
        return table_data
```

### G. Summary Generator
```python
class SummaryGenerator:
    def generate_summary(self, query_results, enhanced_prompt):
        """
        Generate business summary from query results
        """
        # Create executive summary
        # Highlight key findings
        return summary
```

### H. Insight Generator
```python
class InsightGenerator:
    def generate_insights(self, query_results, enhanced_prompt):
        """
        Generate analytical insights from data
        """
        # Identify patterns, trends, anomalies
        # Provide actionable insights
        return insights
```

### I. Visual Chart Generator
```python
class VisualChartGenerator:
    def generate_chart_data(self, query_results, chart_types, enhanced_prompt):
        """
        Transform data for Recharts visualization
        """
        # Convert data to chart-friendly format
        # Generate data for specified chart types
        return chart_data
```

## Custom MCP Client Implementation

### Custom MCP Client for Agent Builder (Created in Backend)
```python
class AgentBuilderMCPClient:
    def __init__(self, mcp_server_url="http://localhost:8090"):
        """
        Custom MCP client specifically for agent builder needs
        Communicates with postgres-mcp server (icap-postgres-mcp)
        Does NOT use icap-mcp client
        """
        self.mcp_server_url = mcp_server_url
        self.session = requests.Session()
    
    def generate_query_from_prompt(self, prompt, view_schemas, workspace_id):
        """
        Generate SQL query from natural language prompt using postgres-mcp server
        Uses existing workspace-based schema metadata
        Enforce strict 10-row limit
        """
        # Send prompt to postgres-mcp server
        # Receive SQL query
        # Enforce LIMIT 10 clause
        return query_with_limit
    
    def execute_customer_db_query(self, query, workspace_id):
        """
        Execute query against customer database via postgres-mcp server
        Uses existing workspace-based customer DB configuration
        """
        # Get customer credentials from workspace config
        # Execute via postgres-mcp server
        # Apply data filtering
        return filtered_results
```

## Agent JSON Structure

The agent configuration will be stored in the existing `workflow_definition` JSONB field of the `agents` table. The structure will be:

```json
{
  "id": "uuid",
  "name": "Agent Name",
  "engine_type": "report|analysis|domain_expert",
  "engine_version": "1.0",
  "description": "Agent Description",
  "user_instruction": "Original user description",
  "enhanced_prompt": "Technical prompt with view details",
  "views_used": ["view1", "view2"],
  "columns_used": ["col1", "col2"],
  "chart_types": ["bar", "line", "pie"],
  "query": "SELECT statement with LIMIT 10",
  "version": 1,
  "created_at": "timestamp",
  "updated_at": "timestamp",
  "agent_spec": {
    "builder_type": "report|analysis|domain_expert",
    "template_id": "template-uuid", // If agent was created from a template
    "semantic_bindings": [], // Semantic mappings between user intent and schema elements
    "execution_strategy": {}, // How the agent should execute its tasks
    "validation_rules": {}, // Rules for validating agent behavior
    "output_formatting": {} // How the output should be formatted
  },
  "workflow": {
    "nodes": [
      {
        "id": "report_agent_builder",
        "type": "agent_builder",
        "service": "report",
        "prompt": "Default builder prompt",
        "position": {"x": 0, "y": 0}
      },
      {
        "id": "semantic_word_picker",
        "type": "agent_service",
        "service": "semantic_word_picker",
        "prompt": "Default semantic word picker prompt from JSON",
        "description": "Extracts keywords and concepts from user prompts",
        "position": {"x": 100, "y": 50}
      },
      {
        "id": "db_view_picker",
        "type": "agent_service",
        "service": "db_view_picker",
        "prompt": "Default DB view picker prompt from JSON",
        "description": "Selects relevant database views based on keywords",
        "position": {"x": 200, "y": 50}
      },
      {
        "id": "user_prompt_enhancer",
        "type": "agent_service",
        "service": "user_prompt_enhancer",
        "prompt": "Default prompt enhancer prompt from JSON",
        "description": "Enhances user prompt with view information",
        "position": {"x": 300, "y": 50}
      },
      {
        "id": "mcp_query_generation",
        "type": "mcp_call",
        "position": {"x": 400, "y": 50}
      },
      {
        "id": "query_validator",
        "type": "agent_service",
        "service": "query_validator",
        "prompt": "Default query validator prompt from JSON",
        "description": "Validates query safety and correctness",
        "position": {"x": 500, "y": 50}
      },
      {
        "id": "execute_query",
        "type": "agent_service",
        "service": "execute_query",
        "prompt": "Default execute query prompt from JSON",
        "description": "Executes query and retrieves data",
        "position": {"x": 600, "y": 50}
      },
      {
        "id": "table_creator",
        "type": "agent_service",
        "service": "table_creator",
        "prompt": "Default table creator prompt from JSON",
        "description": "Creates business-friendly table data",
        "position": {"x": 700, "y": 50}
      },
      {
        "id": "summary_generator",
        "type": "agent_service",
        "service": "summary_generator",
        "prompt": "Default summary generator prompt from JSON",
        "description": "Generates business summary of data",
        "position": {"x": 800, "y": 50}
      },
      {
        "id": "insight_generator",
        "type": "agent_service",
        "service": "insight_generator",
        "prompt": "Default insight generator prompt from JSON",
        "description": "Generates analytical insights",
        "position": {"x": 900, "y": 50}
      },
      {
        "id": "chart_generator",
        "type": "agent_service",
        "service": "chart_generator",
        "prompt": "Default chart generator prompt from JSON",
        "description": "Creates chart data for visualizations",
        "position": {"x": 1000, "y": 50}
      }
    ],
    "edges": [
      {"source": "report_agent_builder", "target": "semantic_word_picker"},
      {"source": "semantic_word_picker", "target": "db_view_picker"},
      {"source": "db_view_picker", "target": "user_prompt_enhancer"},
      {"source": "user_prompt_enhancer", "target": "mcp_query_generation"},
      {"source": "mcp_query_generation", "target": "query_validator"},
      {"source": "query_validator", "target": "execute_query"},
      {"source": "execute_query", "target": "table_creator"},
      {"source": "execute_query", "target": "summary_generator"},
      {"source": "execute_query", "target": "insight_generator"},
      {"source": "execute_query", "target": "chart_generator"}
    ]
  }
}
```

**Note**: This structure will be stored in the existing `workflow_definition` JSONB field of the `agents` table, with additional specific details stored in the `agent_spec_json` field. The `builder_id` field will reference the specific builder type used (report, analysis, or domain_expert), and the `mcp_memory_id` field will support cross-session learning through the MCP integration.

## Implementation Plan

### Phase 1: Foundation (Days 1-3)
- [ ] Create `default_agent_prompts.json` file with default prompts for all 9 agent services
- [ ] Implement `AgentBuilderService` with complete 9-step pipeline
- [ ] Create custom `AgentBuilderMCPClient` in backend (not using icap-mcp client)
- [ ] Implement data filtering service with UUID/JSONB removal
- [ ] Ensure integration with existing `builders` table for tracking builder types

### Phase 2: Service Implementation (Days 4-7)
- [ ] Implement all 9 agent services with proper integration
- [ ] Create execution pipeline for agent execution
- [ ] Integrate with existing schema tables (workspace_data_sources, schema_entities, schema_attributes, schema_relationships) and workspace system
- [ ] Implement strict 10-row limit enforcement at multiple levels
- [ ] Utilize existing `execution_plans` and `execution_steps` tables for execution orchestration

### Phase 3: Agent Enhancement (Days 8-10)
- [ ] Update existing agent files (report_agent.py, analysis_agent.py, domain_expert_agent.py) with new architecture
- [ ] Modify base agent class to support enhanced workflow
- [ ] Update API endpoints to support new agent creation/execution flow
- [ ] Add proper validation and error handling
- [ ] Ensure proper use of `workflow_definition` and `agent_spec_json` fields in agents table

### Phase 4: Integration & Testing (Days 11-14)
- [ ] End-to-end testing of complete workflow
- [ ] Integration testing with postgres-mcp server
- [ ] Frontend integration for agent creation UI
- [ ] Performance optimization and security validation
- [ ] Verification that builder_id correctly references the builders table

## MCP Integration Strategy

### Components:
1. **postgres-mcp Server** (icap-postgres-mcp) - WILL BE USED ✓
   - Provides PostgreSQL intelligence and query generation
   - Used for agent-specific query generation and execution

2. **icap-mcp Client** - WILL NOT BE USED ✗
   - Located in icap-mcp directory
   - Has different purpose than agent builders
   - NOT integrated with agent builder system

3. **Custom Agent Builder MCP Client** - WILL BE CREATED ✓
   - Located in `backend/services/studio/agent_builder_mcp_client.py`
   - Specifically designed for agent builder needs
   - Handles 10-row limit enforcement and data filtering
   - Integrates with existing customer DB config system

## Data Filtering Rules

- Remove all UUID columns
- Remove JSONB columns
- Remove any column containing "id" (except business meaningful ones)
- Remove columns with "_secret", "_token", "_password" patterns
- Remove columns with personal identification data
- Keep only business-meaningful, human-readable data
- Always limit results to maximum 10 rows
- Leverage existing schema intelligence (semantic attributes and entities) to identify business-friendly columns
- Use existing schema relationship metadata to understand column purposes

## Security and Compliance

- Encrypt all customer database credentials
- Implement row-level security
- Ensure query safety (no DROP, UPDATE, DELETE operations)
- Implement audit logging for all queries
- Add data masking for sensitive information
- Enforce read-only operations for all agent queries

## Key Benefits

1. **Database Independence**: Works with any customer database through postgres-mcp
2. **Builder Independence**: Each agent builder operates independently
3. **Scalable Architecture**: Properly orchestrated for enterprise use
4. **Security First**: Multiple layers of validation and safety checks
5. **Business-Focused**: Emphasis on human-readable, business-meaningful results
6. **Extensible**: Easy to add new agent types or services in the future

This comprehensive plan provides a solid foundation for your agentic AI builder system that's database-independent, builder-independent, and properly orchestrated for B2B enterprise use.