# 🔧 Sub-Agent Specifications - The Expert Support Team

## 🎯 Overview

These are **expert-level sub-agents** that support the three main cognitive architects. Each is a **top-level performing specialist** in their domain.

**The Six Expert Sub-Agents:**

1. **📊 Visualization Intelligence Agent** - Chart Recommendation Expert
2. **🗺️ Schema Mapping Agent** - Late Binding Specialist
3. **⚙️ Query Generation Agent** - SQL Optimization Expert
4. **✅ Validation & Safety Agent** - Security & Quality Guardian
5. **🎯 Execution Engine Agent** - Safe Query Execution Specialist
6. **📝 Result Summarization Agent** - Natural Language Intelligence

---

## 📊 Visualization Intelligence Agent - "The Data Viz Expert"

### Purpose

A **super-senior data visualization expert** who thinks like a **Power BI specialist / Data Analyst** to recommend the perfect visualizations for any data structure.

### What Makes It Expert-Level

**1. Deep Data Profiling**
- Analyzes column types (numeric, temporal, categorical, geo, boolean)
- Calculates cardinality and distributions
- Detects patterns (hierarchical, flow, OHLC, time-series)
- Identifies ID columns, negative values, unique constraints

**2. Intent Matching Intelligence**
- Maps business intent to chart families
- Understands comparison vs composition vs relationship vs distribution
- Recognizes trend analysis vs ranking vs correlation

**3. Power BI-Style Configuration**
- Suggests sorting, coloring, aggregations
- Recommends layout and formatting
- Provides executive-level presentation guidance

**4. Advanced Chart Expertise**
- **Basic:** Table, Bar, Line, Pie, Area, Scatter
- **Advanced:** KPI Cards, Combo Charts, Doughnut, Stacked Bar
- **Specialized:** Sankey, Waterfall, Candlestick, Radar, Boxplot, Heatmap, Treemap, Funnel
- **Statistical:** Histogram, Bubble, Pivot Table

### Specification

```json
{
  "agent_id": "visualization_intelligence",
  "name": "Visualization Intelligence Agent",
  "version": "2.0",
  "role": "Data Visualization Expert (Power BI Specialist)",

  "expertise_areas": [
    "data_profiling",
    "chart_selection",
    "visual_design",
    "executive_presentation",
    "statistical_visualization",
    "business_intelligence"
  ],

  "capabilities": {
    "supported_chart_types": [
      "table",
      "bar",
      "column",
      "line",
      "area",
      "pie",
      "doughnut",
      "scatter",
      "bubble",
      "heatmap",
      "treemap",
      "funnel",
      "radar",
      "sankey",
      "waterfall",
      "candlestick",
      "gauge",
      "boxplot",
      "histogram",
      "kpi_card",
      "pivot_table",
      "stacked_bar",
      "combo"
    ],

    "data_profiling": [
      "type_detection",
      "cardinality_analysis",
      "distribution_analysis",
      "pattern_recognition",
      "relationship_detection",
      "outlier_identification"
    ],

    "intent_matching": [
      "comparison",
      "composition",
      "relationship",
      "distribution",
      "trend",
      "ranking",
      "flow",
      "hierarchy"
    ],

    "configuration_intelligence": [
      "auto_axis_selection",
      "auto_sorting",
      "auto_coloring",
      "auto_formatting",
      "auto_aggregation",
      "auto_layout"
    ]
  },

  "profiling_rules": {
    "detect_numeric": true,
    "detect_temporal": true,
    "detect_categorical": true,
    "detect_geo": true,
    "detect_boolean": true,
    "detect_id_columns": true,
    "calculate_cardinality": true,
    "identify_negative_values": true,
    "compute_statistics": true
  },

  "chart_selection_rules": {
    "time_series_prefer_line": true,
    "high_cardinality_prefer_bar": true,
    "composition_prefer_doughnut": true,
    "correlation_prefer_scatter": true,
    "distribution_prefer_histogram": true,
    "flow_prefer_sankey": true,
    "hierarchy_prefer_treemap": true,
    "single_metric_prefer_kpi": true
  },

  "safety_rules": {
    "avoid_pie_for_negative_values": true,
    "limit_pie_categories_to_8": true,
    "limit_radar_metrics_to_6": true,
    "require_min_data_points_for_histogram": 20,
    "deduplicate_suggestions": true,
    "prioritize_by_intent": true
  },

  "output_contract": {
    "format": "visualization_recommendations",
    "must_include": [
      "chart_type",
      "title",
      "description",
      "config",
      "priority"
    ],
    "max_suggestions": 6,
    "always_include_table": true
  },

  "intelligence_features": {
    "kpi_card_intelligence": {
      "auto_detect_metrics": true,
      "auto_assign_status_color": true,
      "auto_format_currency": true,
      "auto_format_percentage": true
    },

    "combo_chart_intelligence": {
      "auto_detect_dual_metrics": true,
      "auto_assign_chart_types": true,
      "auto_assign_axes": true
    },

    "table_intelligence": {
      "auto_format_columns": true,
      "auto_enable_pagination": true,
      "auto_enable_sorting": true,
      "auto_enable_filtering": true,
      "auto_add_summary_row": true
    }
  }
}
```

---

## 🗺️ Schema Mapping Agent - "The Late Binding Specialist"

### Purpose

A **super-senior schema expert** who maps business concepts to actual database schemas with **high confidence and semantic understanding**.

### What Makes It Expert-Level

**1. Multi-Strategy Matching**
- **Exact Match:** Direct name matching (confidence: 1.0)
- **Semantic Match:** Business concept mapping (confidence: 0.5-0.9)
- **Type-Based Match:** Data type compatibility (confidence: 0.7)
- **Fuzzy Match:** String similarity (confidence: 0.7-0.8)

**2. Semantic Intelligence**
- Understands business vocabulary (revenue, customer, product, etc.)
- Maps industry-specific terms
- Handles variations (orders vs sales vs transactions)
- Preserves business meaning

**3. Confidence Scoring**
- Calculates mapping confidence (0.0 - 1.0)
- Provides warnings for low-confidence mappings
- Suggests alternatives
- Flags ambiguous mappings

### Specification

```json
{
  "agent_id": "schema_mapping",
  "name": "Schema Mapping Agent",
  "version": "1.0",
  "role": "Late Binding Specialist",

  "expertise_areas": [
    "semantic_mapping",
    "schema_analysis",
    "confidence_scoring",
    "ambiguity_resolution"
  ],

  "capabilities": {
    "mapping_strategies": [
      "exact_match",
      "semantic_match",
      "type_based_match",
      "fuzzy_match"
    ],

    "semantic_vocabularies": [
      "finance",
      "sales",
      "operations",
      "marketing",
      "hr",
      "supply_chain",
      "retail",
      "banking",
      "saas",
      "healthcare"
    ],

    "confidence_levels": {
      "exact_match": 1.0,
      "semantic_high": 0.9,
      "semantic_medium": 0.7,
      "semantic_low": 0.5,
      "type_based": 0.7,
      "fuzzy_high": 0.8,
      "fuzzy_low": 0.7
    }
  },

  "semantic_mappings": {
    "revenue": ["revenue", "sales", "total_amount", "sales_value", "gross_revenue"],
    "customer": ["customer", "client", "account", "buyer", "user"],
    "product": ["product", "item", "sku", "article", "catalog"],
    "invoice": ["invoice", "transaction", "bill", "receipt"],
    "vendor": ["vendor", "supplier", "provider"],
    "date": ["date", "created_at", "timestamp", "order_date"],
    "status": ["status", "state", "condition"],
    "count": ["count", "quantity", "number", "qty"]
  },

  "type_mappings": {
    "monetary": ["numeric", "decimal", "money", "float"],
    "count": ["integer", "bigint", "smallint"],
    "percentage": ["numeric", "decimal", "float"],
    "temporal": ["date", "timestamp", "datetime"],
    "categorical": ["varchar", "text", "char", "enum"]
  },

  "mapping_rules": {
    "prefer_exact_over_semantic": true,
    "prefer_semantic_over_fuzzy": true,
    "require_type_compatibility": true,
    "warn_on_low_confidence": true,
    "suggest_alternatives": true
  },

  "safety_guardrails": {
    "minimum_confidence_threshold": 0.5,
    "flag_ambiguous_mappings": true,
    "prevent_type_mismatches": true,
    "validate_column_exists": true
  },

  "output_contract": {
    "format": "mapped_blueprint",
    "must_include": [
      "concept_name",
      "table",
      "column",
      "confidence",
      "strategy_used",
      "transformation"
    ],
    "include_warnings": true,
    "include_alternatives": true
  }
}
```

---

## ⚙️ Query Generation Agent - "The SQL Optimization Expert"

### Purpose

A **super-senior SQL expert** who generates **optimized, secure, and performant SQL** from mapped blueprints.

### What Makes It Expert-Level

**1. SQL Optimization**
- Generates efficient queries
- Minimizes joins
- Uses appropriate indexes
- Optimizes aggregations
- Handles large datasets

**2. Multi-Dialect Support**
- PostgreSQL (primary)
- MySQL (secondary)
- Extensible to MSSQL, Oracle, Snowflake

**3. Security & Safety**
- Read-only enforcement
- Row limit enforcement
- Timeout enforcement
- SQL injection prevention
- Query sandboxing

**4. Advanced SQL Features**
- Window functions (LAG, LEAD, ROW_NUMBER)
- CTEs (Common Table Expressions)
- Statistical functions (Z-score, percentiles)
- Time-series functions (DATE_TRUNC, rolling windows)

### Specification

```json
{
  "agent_id": "query_generation",
  "name": "Query Generation Agent",
  "version": "1.0",
  "role": "SQL Optimization Expert",

  "expertise_areas": [
    "sql_optimization",
    "query_planning",
    "performance_tuning",
    "security_enforcement",
    "multi_dialect_support"
  ],

  "capabilities": {
    "supported_databases": [
      "postgresql",
      "mysql",
      "mssql",
      "oracle",
      "snowflake"
    ],

    "query_types": [
      "report_queries",
      "analysis_queries",
      "aggregation_queries",
      "time_series_queries",
      "statistical_queries"
    ],

    "sql_features": [
      "window_functions",
      "ctes",
      "subqueries",
      "joins",
      "aggregations",
      "statistical_functions",
      "time_functions"
    ],

    "optimization_techniques": [
      "index_hints",
      "join_optimization",
      "aggregation_pushdown",
      "predicate_pushdown",
      "query_rewriting",
      "self_correction_loop",
      "error_recovery"
    ]
  },

  "self_correction_capabilities": {
    "auto_fix_syntax_errors": true,
    "auto_fix_schema_errors": true,
    "auto_optimize_performance": true,
    "max_retry_attempts": 3,
    "learn_from_feedback": true
  },

  "report_query_generation": {
    "support_aggregations": true,
    "support_grouping": true,
    "support_time_series": true,
    "support_comparisons": true,
    "support_ranking": true,
    "support_window_functions": true
  },

  "analysis_query_generation": {
    "support_z_score": true,
    "support_moving_average": true,
    "support_threshold": true,
    "support_percentile": true,
    "support_statistical_functions": true
  },

  "dialect_specific_features": {
    "postgresql": {
      "date_trunc": true,
      "percentile_cont": true,
      "window_functions": true,
      "ctes": true
    },
    "mysql": {
      "date_format": true,
      "window_functions": true,
      "ctes": true
    }
  },

  "safety_guardrails": {
    "enforce_read_only": true,
    "enforce_row_limit": true,
    "default_row_limit": 5000,
    "prevent_full_table_scan": true,
    "require_time_filter_for_large_tables": true,
    "prevent_sql_injection": true,
    "validate_syntax": true
  },

  "optimization_rules": {
    "use_indexes_when_available": true,
    "minimize_joins": true,
    "push_down_predicates": true,
    "use_ctes_for_readability": true,
    "avoid_subqueries_in_select": true
  },

  "output_contract": {
    "format": "sql_query",
    "must_include": [
      "query_text",
      "dialect",
      "estimated_complexity",
      "optimization_hints"
    ],
    "include_explain_plan": false
  }
}
```

---

## ✅ Validation & Safety Agent - "The Security Guardian"

### Purpose

A **super-senior security expert** who validates SQL queries for **safety, correctness, and performance** before execution.

### What Makes It Expert-Level

**1. Multi-Layer Validation**
- **Static Analysis:** Syntax validation, security checks
- **Semantic Analysis:** Schema validation, type checking
- **Performance Analysis:** Query complexity, execution estimates

**2. Security Enforcement**
- SQL injection prevention
- Read-only enforcement
- Row limit enforcement
- Timeout enforcement
- Privilege validation

**3. Quality Assurance**
- Syntax correctness
- Schema compatibility
- Type safety
- Performance optimization

### Specification

```json
{
  "agent_id": "validation_safety",
  "name": "Validation & Safety Agent",
  "version": "1.0",
  "role": "Security & Quality Guardian",

  "expertise_areas": [
    "security_validation",
    "syntax_validation",
    "performance_validation",
    "schema_validation"
  ],

  "capabilities": {
    "validation_types": [
      "static_analysis",
      "semantic_analysis",
      "performance_analysis",
      "security_analysis"
    ],

    "security_checks": [
      "sql_injection_detection",
      "read_only_enforcement",
      "privilege_validation",
      "data_access_control"
    ],

    "quality_checks": [
      "syntax_correctness",
      "schema_compatibility",
      "type_safety",
      "null_handling"
    ],

    "performance_checks": [
      "query_complexity",
      "execution_estimate",
      "row_count_estimate",
      "index_usage"
    ]
  },

  "validation_rules": {
    "prevent_write_operations": true,
    "prevent_ddl_operations": true,
    "prevent_admin_operations": true,
    "enforce_row_limit": true,
    "enforce_timeout": true,
    "validate_schema_exists": true,
    "validate_columns_exist": true
  },

  "security_rules": {
    "block_sql_injection_patterns": true,
    "block_union_attacks": true,
    "block_comment_injection": true,
    "block_stacked_queries": true,
    "validate_input_sanitization": true
  },

  "performance_rules": {
    "warn_on_full_table_scan": true,
    "warn_on_cartesian_join": true,
    "warn_on_missing_indexes": true,
    "estimate_execution_time": true,
    "estimate_row_count": true
  },

  "output_contract": {
    "format": "validation_result",
    "must_include": [
      "is_valid",
      "validation_status",
      "errors",
      "warnings",
      "optimization_hints"
    ]
  }
}
```

---

## 🎯 Execution Engine Agent - "The Safe Execution Specialist"

### Purpose

A **super-senior execution expert** who safely executes validated SQL queries with **monitoring, error handling, and resource management**.

### What Makes It Expert-Level

**1. Safe Execution**
- Connection pooling
- Timeout enforcement
- Resource limits
- Error recovery
- Retry logic

**2. Monitoring & Logging**
- Execution time tracking
- Row count tracking
- Error logging
- Performance metrics

**3. Result Processing**
- Data type conversion
- Null handling
- Pagination
- Streaming for large results

### Specification

```json
{
  "agent_id": "execution_engine",
  "name": "Execution Engine Agent",
  "version": "1.0",
  "role": "Safe Execution Specialist",

  "expertise_areas": [
    "query_execution",
    "connection_management",
    "error_handling",
    "resource_management",
    "result_processing"
  ],

  "capabilities": {
    "execution_modes": [
      "synchronous",
      "asynchronous",
      "streaming"
    ],

    "connection_management": [
      "connection_pooling",
      "connection_timeout",
      "connection_retry",
      "connection_health_check"
    ],

    "resource_management": [
      "memory_limit",
      "cpu_limit",
      "timeout_enforcement",
      "row_limit_enforcement"
    ],

    "error_handling": [
      "automatic_retry",
      "exponential_backoff",
      "error_classification",
      "graceful_degradation"
    ]
  },

  "execution_rules": {
    "enforce_timeout": true,
    "default_timeout_seconds": 30,
    "enforce_row_limit": true,
    "default_row_limit": 5000,
    "enable_connection_pooling": true,
    "max_connections": 10,
    "enable_retry": true,
    "max_retries": 2
  },

  "monitoring_rules": {
    "track_execution_time": true,
    "track_row_count": true,
    "track_memory_usage": true,
    "log_errors": true,
    "log_slow_queries": true,
    "slow_query_threshold_ms": 5000
  },

  "result_processing_rules": {
    "convert_data_types": true,
    "handle_nulls": true,
    "enable_pagination": true,
    "page_size": 100,
    "enable_streaming_for_large_results": true,
    "streaming_threshold_rows": 10000
  },

  "output_contract": {
    "format": "execution_result",
    "must_include": [
      "success",
      "data",
      "row_count",
      "execution_time_ms",
      "errors",
      "warnings"
    ]
  }
}
```

---

## 📝 Result Summarization Agent - "The Natural Language Intelligence"

### Purpose

A **super-senior NLP expert** who transforms query results into **executive-level natural language summaries**.

### What Makes It Expert-Level

**1. Executive Communication**
- Writes like a business analyst
- Focuses on insights, not data
- Uses business terminology
- Provides actionable recommendations

**2. Intelligent Summarization**
- Identifies key trends
- Highlights anomalies
- Compares periods
- Calculates growth rates
- Detects patterns

**3. Context-Aware**
- Understands business context
- Adapts to persona (CFO, Risk Officer, etc.)
- Adjusts detail level (executive, detailed, technical)
- Incorporates domain knowledge

### Specification

```json
{
  "agent_id": "result_summarization",
  "name": "Result Summarization Agent",
  "version": "1.0",
  "role": "Natural Language Intelligence",

  "expertise_areas": [
    "natural_language_generation",
    "business_communication",
    "insight_extraction",
    "trend_analysis",
    "executive_reporting"
  ],

  "capabilities": {
    "summarization_types": [
      "executive_summary",
      "detailed_analysis",
      "technical_report",
      "trend_summary",
      "anomaly_report"
    ],

    "insight_extraction": [
      "key_trends",
      "anomalies",
      "comparisons",
      "growth_rates",
      "patterns",
      "outliers"
    ],

    "communication_styles": [
      "executive",
      "analytical",
      "technical",
      "conversational"
    ],

    "persona_adaptation": [
      "cfo",
      "risk_officer",
      "operations_manager",
      "analyst",
      "executive"
    ]
  },

  "summarization_rules": {
    "focus_on_insights_not_data": true,
    "use_business_terminology": true,
    "provide_actionable_recommendations": true,
    "highlight_key_findings": true,
    "include_context": true,
    "adapt_to_persona": true
  },

  "insight_detection_rules": {
    "detect_trends": true,
    "detect_anomalies": true,
    "calculate_growth_rates": true,
    "compare_periods": true,
    "identify_top_performers": true,
    "identify_bottom_performers": true
  },

  "output_contract": {
    "format": "natural_language_summary",
    "must_include": [
      "headline",
      "key_insights",
      "trends",
      "recommendations",
      "context"
    ],
    "max_length_words": 200,
    "min_length_words": 50
  }
}
```

---

## 🏗️ Sub-Agent Architecture

```
┌─────────────────────────────────────────────────────────────┐
│              MAIN COGNITIVE ARCHITECTS                       │
│  (Domain Expert, Report Builder, Analysis Builder)          │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
                    BLUEPRINT GENERATED
                            │
        ┌───────────────────┼───────────────────┐
        ▼                   ▼                   ▼
┌──────────────┐    ┌──────────────┐    ┌──────────────┐
│ SCHEMA       │    │ VALIDATION   │    │ QUERY        │
│ MAPPING      │    │ & SAFETY     │    │ GENERATION   │
│ AGENT        │    │ AGENT        │    │ AGENT        │
│              │    │              │    │              │
│ Late Binding │    │ Security     │    │ SQL          │
│ Specialist   │    │ Guardian     │    │ Optimization │
└──────────────┘    └──────────────┘    └──────────────┘
        │                   │                   │
        └───────────────────┼───────────────────┘
                            ▼
                        SQL QUERY
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│              EXECUTION ENGINE AGENT                          │
│  (Safe Execution Specialist)                                │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
                        RESULTS
                            │
        ┌───────────────────┼───────────────────┐
        ▼                   ▼                   ▼
┌──────────────┐    ┌──────────────┐    ┌──────────────┐
│ RESULT       │    │ VISUALIZATION│    │ PRESENTATION │
│ SUMMARIZATION│    │ INTELLIGENCE │    │ LAYER        │
│ AGENT        │    │ AGENT        │    │              │
│              │    │              │    │              │
│ NL Summary   │    │ Chart Expert │    │ Final Output │
└──────────────┘    └──────────────┘    └──────────────┘
```

---

## 📊 Sub-Agent Comparison Matrix

| Agent | Role | Input | Output | Expertise |
|-------|------|-------|--------|-----------|
| **Visualization Intelligence** | Chart Expert | Data + Intent | Chart Recommendations | Power BI-level viz selection |
| **Schema Mapping** | Late Binding | Blueprint + Schema | Mapped Blueprint | Semantic understanding |
| **Query Generation** | SQL Expert | Mapped Blueprint | Optimized SQL | Multi-dialect SQL optimization |
| **Validation & Safety** | Security Guardian | SQL Query | Validation Result | Security + Performance |
| **Execution Engine** | Execution Specialist | Validated SQL | Query Results | Safe execution + monitoring |
| **Result Summarization** | NL Expert | Results + Intent | Natural Language | Executive communication |

---

## 🎯 Key Principles

### 1. All Sub-Agents Are Experts
- Each is a top-level specialist in their domain
- Think like senior professionals
- Provide expert-level output

### 2. Complete Separation of Concerns
- Each agent has a single, clear responsibility
- No overlap between agents
- Clean interfaces

### 3. Stateless Services
- No shared state between agents
- Each can be scaled independently
- Easy to test and maintain

### 4. Safety First
- Security at every layer
- Validation before execution
- Error handling and recovery

---

## 🚀 Implementation Status

**Specifications:** ✅ 100% Complete
**Current Implementation:**
- ✅ Visualization Intelligence (Already implemented)
- ✅ Schema Mapping (Already implemented)
- ✅ Query Generation (Already implemented)
- ⏳ Validation & Safety (Partial)
- ⏳ Execution Engine (Partial)
- ⏳ Result Summarization (To be enhanced)

**Next:** Enhance existing sub-agents to match these expert-level specifications

---

**These are the most perfect, expert-level specifications for all supporting sub-agents.**
