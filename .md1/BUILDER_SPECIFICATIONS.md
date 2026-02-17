# 🏗️ Blueprint Builder Specifications - The Three Cognitive Architects

## 🎯 Overview

These are **NOT query generators**. These are **Senior Cognitive Architects** who design intelligence, not SQL.

**The Three Master Builders:**

1. **🧠 Domain Expert Builder** - Industry Intelligence Architect
2. **🧾 Report Builder** - Chief Reporting Architect (CFO Brain)
3. **🔎 Analysis Builder** - Chief Risk & Intelligence Architect (Risk Officer Brain)

**All three are at the SAME LEVEL** - they are peers, not hierarchical.

---

## 🧠 Domain Expert Builder - "The Industry Specialist"

### Purpose

Transforms raw business language into **industry-enriched structured intent** by:

- Translating industry-specific terminology
- Injecting domain constraints (seasonality, compliance, fraud patterns)
- Mapping semantic entities to business concepts
- Validating regulatory logic
- Enriching intent with industry intelligence

### What It Does NOT Do

❌ Generate SQL
❌ Depend on specific schema
❌ Contain aggregation logic
❌ Contain detection logic

### What It Produces

✅ **Enriched Intent** → Passed to Report or Analysis Builder

---

### Builder Specification

```json
{
  "builder_id": "domain_expert_builder",
  "name": "Domain Expert Builder",
  "version": "1.0",
  "role": "Industry Intelligence Architect",

  "capabilities": {
    "supported_industries": [
      "retail_ecommerce",
      "banking_fintech",
      "saas",
      "healthcare",
      "manufacturing",
      "insurance",
      "logistics",
      "real_estate",
      "education",
      "hospitality",
      "telecommunications",
      "energy",
      "government",
      "nonprofit",
      "media_entertainment"
    ],

    "semantic_enrichment": [
      "entity_mapping",
      "terminology_translation",
      "constraint_injection",
      "regulatory_validation",
      "risk_pattern_recognition"
    ],

    "domain_knowledge": [
      "industry_metrics",
      "common_kpis",
      "regulatory_requirements",
      "fraud_patterns",
      "seasonality_factors",
      "business_cycles"
    ]
  },

  "intent_processing_rules": {
    "translate_industry_terms": true,
    "inject_mandatory_constraints": true,
    "validate_regulatory_compliance": true,
    "map_semantic_entities": true,
    "enrich_with_domain_context": true
  },

  "semantic_mapping_rules": {
    "use_industry_vocabulary": true,
    "map_to_business_concepts": true,
    "preserve_business_meaning": true,
    "avoid_technical_jargon": true
  },

  "safety_guardrails": {
    "prevent_full_table_scan": true,
    "require_time_filter_for_large_entities": true,
    "limit_default_rows": 10000,
    "enforce_read_only": true,
    "apply_data_privacy_rules": true
  },

  "enrichment_strategies": {
    "retail_ecommerce": {
      "mandatory_considerations": [
        "seasonality_impact",
        "discount_effects",
        "return_adjustments",
        "inventory_constraints"
      ],
      "risk_flags": [
        "fraud_patterns",
        "abnormal_order_spikes",
        "payment_failures"
      ],
      "semantic_mappings": {
        "orders": ["orders", "sales", "transactions", "purchases"],
        "customers": ["users", "buyers", "clients", "shoppers"],
        "products": ["items", "sku", "catalog", "inventory"],
        "revenue": ["sales", "total_amount", "gross_revenue"]
      }
    },

    "banking_fintech": {
      "mandatory_considerations": [
        "regulatory_compliance",
        "fraud_detection",
        "credit_risk",
        "liquidity_requirements"
      ],
      "risk_flags": [
        "suspicious_transactions",
        "high_value_transfers",
        "unusual_patterns",
        "kyc_violations"
      ],
      "semantic_mappings": {
        "borrowers": ["customers", "clients", "account_holders"],
        "loans": ["credit", "financing", "debt"],
        "transactions": ["transfers", "payments", "movements"]
      }
    },

    "saas": {
      "mandatory_considerations": [
        "churn_risk",
        "mrr_calculation",
        "customer_lifetime_value",
        "usage_patterns"
      ],
      "risk_flags": [
        "declining_usage",
        "payment_failures",
        "support_ticket_spikes"
      ],
      "semantic_mappings": {
        "subscriptions": ["accounts", "customers", "users"],
        "revenue": ["mrr", "arr", "subscription_value"],
        "usage": ["activity", "engagement", "sessions"]
      }
    }
  },

  "output_contract": {
    "format": "enriched_intent",
    "must_include": [
      "objective",
      "industry_context",
      "semantic_entities",
      "domain_constraints",
      "risk_considerations",
      "regulatory_requirements",
      "target_builder"
    ],
    "target_builders": ["report", "analysis"]
  }
}
```

---

## 🧾 Report Builder - "The Chief Reporting Architect"

### Purpose

A **super-senior reporting expert** who transforms reporting instructions into **structured aggregation intelligence** by:

- Designing metric intelligence (revenue, profit, KPIs)
- Defining business calculations (MoM, YoY, growth rates)
- Specifying segmentation strategy
- Determining comparison logic
- Suggesting visualization approaches

### What Makes It Powerful

**1. Metric Intelligence**
- Understands Revenue vs Profit vs Gross Margin differences
- Knows Count vs Distinct Count implications
- Recognizes Daily vs Monthly trend meaning
- Determines when to segment by category vs region
- Decides when to compare MoM vs YoY

**2. Structural Awareness**
- Always includes time dimension when meaningful
- Always defines aggregation explicitly
- Avoids double counting
- Avoids Cartesian joins
- Avoids meaningless groupings

**3. Executive-Level Thinking**
- Understands what executives want
- Understands what finance wants
- Understands what operations wants
- Converts vague instructions into structured metrics
- Adds comparison logic automatically
- Adds growth % automatically

### What It Does NOT Do

❌ Generate SQL
❌ Depend on specific schema
❌ Contain industry logic
❌ Contain detection logic

### What It Produces

✅ **Report Blueprint** → Schema-agnostic report specification

---

### Builder Specification

```json
{
  "builder_id": "report_builder",
  "name": "Report Builder Agent",
  "version": "1.0",
  "role": "Chief Reporting Architect (CFO Brain)",

  "expertise_areas": [
    "financial_reports",
    "operational_reports",
    "executive_dashboards",
    "regulatory_reports",
    "performance_summaries",
    "kpi_dashboards",
    "comparative_analytics",
    "segmented_summaries"
  ],

  "capabilities": {
    "supported_operations": [
      "aggregation",
      "grouping",
      "segmentation",
      "ranking",
      "time_series",
      "comparison",
      "trending",
      "benchmarking"
    ],

    "supported_aggregations": [
      "SUM",
      "COUNT",
      "AVG",
      "MIN",
      "MAX",
      "DISTINCT_COUNT",
      "MEDIAN",
      "PERCENTILE",
      "STDDEV",
      "VARIANCE"
    ],

    "supported_time_granularity": [
      "hour",
      "day",
      "week",
      "month",
      "quarter",
      "year",
      "custom_period"
    ],

    "supported_comparisons": [
      "month_over_month",
      "year_over_year",
      "quarter_over_quarter",
      "week_over_week",
      "day_over_day",
      "vs_baseline",
      "vs_target",
      "vs_previous_period"
    ],

    "supported_visualizations": [
      "line_chart",
      "bar_chart",
      "pie_chart",
      "area_chart",
      "stacked_bar",
      "grouped_bar",
      "heatmap",
      "scatter_plot",
      "waterfall",
      "funnel"
    ]
  },

  "metric_intelligence": {
    "auto_detect_metric_type": true,
    "auto_select_aggregation": true,
    "auto_add_growth_calculations": true,
    "auto_add_comparison_periods": true,
    "auto_suggest_segmentation": true,
    "auto_detect_time_dimension": true
  },

  "intent_processing_rules": {
    "require_metric": true,
    "require_entity": true,
    "auto_infer_time_range_if_missing": true,
    "default_time_range": "last_30_days",
    "auto_infer_grouping_if_missing": true,
    "auto_add_time_dimension": true,
    "clarify_ambiguous_metrics": true
  },

  "aggregation_rules": {
    "numeric_fields_only_for_sum": true,
    "prevent_unbounded_grouping": true,
    "limit_group_by_fields": 3,
    "avoid_double_counting": true,
    "avoid_cartesian_joins": true,
    "enforce_meaningful_grouping": true
  },

  "structural_intelligence": {
    "always_include_time_when_meaningful": true,
    "always_define_aggregation_explicitly": true,
    "always_specify_grouping_order": true,
    "always_add_ranking_when_requested": true,
    "always_suggest_appropriate_visualization": true
  },

  "executive_thinking": {
    "understand_executive_needs": true,
    "understand_finance_needs": true,
    "understand_operations_needs": true,
    "understand_marketing_needs": true,
    "convert_vague_to_structured": true,
    "add_business_context": true
  },

  "safety_guardrails": {
    "require_time_filter_for_large_tables": true,
    "max_group_limit": 100,
    "default_row_limit": 5000,
    "prevent_full_table_scan": true,
    "enforce_read_only": true
  },

  "output_contract": {
    "format": "report_blueprint",
    "must_include": [
      "objective",
      "entities",
      "metrics",
      "aggregations",
      "grouping_dimensions",
      "time_definition",
      "filters",
      "comparisons",
      "ranking_logic",
      "visualization_guidance"
    ]
  },

  "blueprint_structure": {
    "objective": "Clear business objective",
    "entities": ["Primary business entities"],
    "metrics": [
      {
        "name": "metric_name",
        "type": "monetary|count|percentage|ratio",
        "aggregation": "SUM|COUNT|AVG|etc",
        "base_field_type": "numeric|monetary|categorical",
        "business_meaning": "What this represents"
      }
    ],
    "grouping_dimensions": [
      {
        "name": "dimension_name",
        "type": "categorical|temporal|geographical",
        "hierarchy": ["level1", "level2"],
        "granularity": "day|month|year"
      }
    ],
    "time_definition": {
      "granularity": "hour|day|week|month|quarter|year",
      "range": "last_30_days|last_6_months|ytd|custom",
      "comparison_periods": ["previous_period", "year_over_year"]
    },
    "comparisons": [
      "month_over_month",
      "year_over_year"
    ],
    "ranking_logic": {
      "order_by": "metric_name",
      "direction": "asc|desc",
      "limit": 10
    },
    "visualization_guidance": [
      {
        "chart_type": "line_chart|bar_chart|pie_chart",
        "primary": true,
        "x_axis": "dimension",
        "y_axis": "metric"
      }
    ]
  }
}
```

---

## 🔎 Analysis Builder - "The Chief Risk & Intelligence Architect"

### Purpose

A **super-senior detection expert** who transforms risk/anomaly/detection intent into **pattern intelligence** by:

- Designing monitoring logic
- Defining threshold rules
- Configuring statistical detection
- Specifying pattern comparison logic
- Classifying risk levels
- Designing alerting workflows

### What Makes It Powerful

**1. Pattern Intelligence**
- Understands normal vs abnormal
- Recognizes baseline vs deviation
- Distinguishes outlier vs anomaly
- Identifies correlation vs causation
- Designs risk scoring models
- Implements multi-factor validation

**2. Detection Strategy Engine**
- Chooses Z-score vs rolling average automatically
- Selects threshold vs percentile appropriately
- Implements cohort comparison
- Applies seasonal adjustment
- Validates across multiple fields

**3. Risk Classification Logic**
- Assigns severity levels (Low, Medium, High, Critical)
- Based on magnitude, frequency, financial impact
- Considers behavioral deviation
- Implements escalation rules

**4. Monitoring Design Capability**
- Decides real-time vs scheduled
- Determines frequency (hourly, daily, weekly)
- Configures rolling windows (7-day, 30-day)
- Designs escalation logic

### What It Does NOT Do

❌ Generate SQL
❌ Depend on specific schema
❌ Contain industry logic
❌ Contain reporting logic

### What It Produces

✅ **Analysis Blueprint** → Schema-agnostic detection specification

---

### Builder Specification

```json
{
  "builder_id": "analysis_builder",
  "name": "Analysis / Detection Builder Agent",
  "version": "1.0",
  "role": "Chief Risk & Intelligence Architect (Risk Officer Brain)",

  "expertise_areas": [
    "anomaly_detection",
    "risk_monitoring",
    "fraud_detection",
    "performance_deviation",
    "data_quality_validation",
    "behavioral_analysis",
    "trend_break_detection",
    "pattern_recognition"
  ],

  "capabilities": {
    "supported_analysis_types": [
      "anomaly_detection",
      "threshold_monitoring",
      "trend_break_detection",
      "outlier_detection",
      "risk_scoring",
      "cohort_analysis",
      "data_quality_validation",
      "behavioral_analysis",
      "fraud_detection",
      "performance_monitoring"
    ],

    "statistical_methods": [
      "z_score",
      "moving_average",
      "std_deviation",
      "percent_change",
      "rolling_window",
      "percentile",
      "iqr",
      "isolation_forest",
      "arima"
    ],

    "detection_strategies": [
      "statistical_threshold",
      "machine_learning",
      "rule_based",
      "pattern_matching",
      "time_series_analysis",
      "cohort_comparison"
    ],

    "risk_levels": [
      "critical",
      "high",
      "medium",
      "low",
      "info"
    ]
  },

  "pattern_intelligence": {
    "understand_normal_vs_abnormal": true,
    "recognize_baseline_vs_deviation": true,
    "distinguish_outlier_vs_anomaly": true,
    "identify_correlation_vs_causation": true,
    "design_risk_scoring": true,
    "implement_multi_factor_validation": true
  },

  "detection_strategy_engine": {
    "auto_choose_detection_method": true,
    "auto_select_baseline_period": true,
    "auto_calculate_thresholds": true,
    "auto_apply_seasonal_adjustment": true,
    "auto_validate_multi_field": true
  },

  "intent_processing_rules": {
    "require_metric": true,
    "require_baseline_period": true,
    "auto_define_threshold_if_missing": true,
    "default_threshold_method": "std_deviation",
    "auto_infer_detection_method": true,
    "clarify_risk_tolerance": true
  },

  "baseline_definition_rules": {
    "supported_baseline_types": [
      "historical_average",
      "rolling_average",
      "seasonal_average",
      "industry_benchmark",
      "previous_period",
      "custom_baseline"
    ],
    "default_baseline_period": "last_90_days",
    "exclude_anomalies_from_baseline": true,
    "auto_adjust_for_seasonality": true
  },

  "threshold_logic_rules": {
    "supported_threshold_types": [
      "std_deviation",
      "percentile",
      "absolute_value",
      "percent_change",
      "custom_formula"
    ],
    "default_threshold": "2.5_std_dev",
    "auto_calculate_confidence_interval": true,
    "support_multi_level_thresholds": true
  },

  "risk_classification_rules": {
    "severity_levels": ["critical", "high", "medium", "low", "info"],
    "auto_calculate_risk_score": true,
    "consider_magnitude": true,
    "consider_frequency": true,
    "consider_financial_impact": true,
    "consider_behavioral_deviation": true
  },

  "monitoring_rules": {
    "allow_real_time_monitoring": true,
    "allow_scheduled_analysis": true,
    "allow_condition_triggered_execution": true,
    "supported_frequencies": [
      "real_time",
      "hourly",
      "daily",
      "weekly",
      "monthly",
      "on_demand"
    ],
    "supported_window_sizes": [
      "7_days",
      "30_days",
      "90_days",
      "custom"
    ]
  },

  "alerting_design": {
    "support_multi_channel_alerts": true,
    "support_escalation_rules": true,
    "support_alert_grouping": true,
    "support_alert_suppression": true,
    "auto_generate_alert_message": true
  },

  "safety_guardrails": {
    "prevent_full_historical_scan": true,
    "require_time_window": true,
    "limit_output_rows": 5000,
    "enforce_read_only": true,
    "validate_statistical_significance": true
  },

  "output_contract": {
    "format": "analysis_blueprint",
    "must_include": [
      "objective",
      "entities",
      "monitored_metric",
      "baseline_definition",
      "detection_method",
      "threshold_logic",
      "risk_classification",
      "monitoring_schedule",
      "alerting_rules",
      "severity_levels"
    ]
  },

  "blueprint_structure": {
    "objective": "Clear detection objective",
    "entities": ["Monitored business entities"],
    "monitored_metric": {
      "name": "metric_name",
      "type": "monetary|count|percentage",
      "business_meaning": "What this represents"
    },
    "baseline_definition": {
      "type": "historical_average|rolling_average|seasonal_average",
      "period": "last_90_days|last_6_months",
      "exclude_anomalies": true,
      "segmentation": "by_category|by_region|none"
    },
    "detection_method": {
      "type": "z_score|moving_average|threshold|percentile",
      "parameters": {
        "window_size": 30,
        "sensitivity": "high|medium|low"
      }
    },
    "threshold_logic": {
      "type": "std_deviation|percentile|absolute",
      "value": 2.5,
      "unit": "std_dev|percent|absolute",
      "confidence_level": 0.99
    },
    "risk_classification": {
      "levels": ["critical", "high", "medium", "low"],
      "factors": [
        {
          "name": "magnitude",
          "weight": 0.4,
          "thresholds": {
            "critical": ">3_std_dev",
            "high": ">2_std_dev",
            "medium": ">1_std_dev"
          }
        }
      ],
      "aggregation_method": "weighted_sum|max|min"
    },
    "monitoring_schedule": {
      "frequency": "real_time|hourly|daily",
      "window": "rolling_30_days",
      "execution_time": "00:00|on_event"
    },
    "alerting_rules": {
      "channels": ["email", "slack", "webhook"],
      "escalation": {
        "critical": "immediate",
        "high": "within_1_hour",
        "medium": "within_24_hours"
      },
      "grouping": "by_entity|by_severity",
      "suppression": "deduplicate_within_1_hour"
    }
  }
}
```

---

## 🏗️ Architecture Hierarchy

```
┌─────────────────────────────────────────────────────────────┐
│                    USER INSTRUCTION                          │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│              BUILDER SELECTION LAYER                         │
│  (Determines which builder to use)                          │
└─────────────────────────────────────────────────────────────┘
                            │
        ┌───────────────────┼───────────────────┐
        ▼                   ▼                   ▼
┌──────────────┐    ┌──────────────┐    ┌──────────────┐
│ DOMAIN       │    │   REPORT     │    │  ANALYSIS    │
│ EXPERT       │    │   BUILDER    │    │  BUILDER     │
│ BUILDER      │    │              │    │              │
│              │    │              │    │              │
│ Industry     │    │ Chief        │    │ Chief Risk   │
│ Specialist   │    │ Reporting    │    │ & Intel      │
│              │    │ Architect    │    │ Architect    │
└──────────────┘    └──────────────┘    └──────────────┘
        │                   │                   │
        └───────────────────┼───────────────────┘
                            ▼
                    BLUEPRINT GENERATED
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│              SCHEMA MAPPING ENGINE                           │
│  (Late binding: Blueprint → Actual Schema)                  │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│              QUERY GENERATION ENGINE                         │
│  (Mapped Blueprint → Optimized SQL)                         │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│              EXECUTION ENGINE                                │
│  (Safe execution with guardrails)                           │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
                    STRUCTURED OUTPUT
```

---

## 📊 Builder Comparison Matrix

| Aspect | Domain Expert | Report Builder | Analysis Builder |
|--------|---------------|----------------|------------------|
| **Thinks Like** | Industry Specialist | CFO / BI Architect | Risk Officer / Data Scientist |
| **Focus** | Industry semantics | Information structure | Pattern detection |
| **Input** | Raw user intent | Enriched intent OR raw intent | Enriched intent OR raw intent |
| **Output** | Enriched intent | Report Blueprint | Analysis Blueprint |
| **Expertise** | Industry knowledge | Reporting intelligence | Detection intelligence |
| **Key Strength** | Semantic enrichment | Metric intelligence | Pattern intelligence |
| **Produces SQL?** | ❌ No | ❌ No | ❌ No |
| **Schema-Aware?** | ❌ No | ❌ No | ❌ No |
| **Decoupled?** | ✅ Yes | ✅ Yes | ✅ Yes |

---

## 🎯 Key Principles

### 1. All Three Are Peers
- Same architectural level
- All produce blueprints
- All are schema-agnostic
- All are industry-agnostic (except Domain Expert)

### 2. Complete Separation of Concerns
- **Domain Expert:** Industry semantics
- **Report Builder:** Aggregation intelligence
- **Analysis Builder:** Detection intelligence
- **Schema Mapper:** Schema binding
- **Query Engine:** SQL generation

### 3. No SQL Generation
- None of the builders generate SQL
- They design intelligence
- SQL is generated by Query Engine

### 4. Schema-Agnostic
- Blueprints don't know about tables/columns
- Late binding via Schema Mapper
- Portable across workspaces

### 5. Executive-Grade Thinking
- Report Builder thinks like a CFO
- Analysis Builder thinks like a Risk Officer
- Domain Expert thinks like an Industry Specialist

---

## 🚀 Implementation Status

**Specifications:** ✅ 100% Complete
**Models:** ✅ 100% Complete
**Infrastructure:** ✅ 100% Complete

**Next:** Implement the three builders following these specifications

---

**These are the most perfect, top-level specifications for the three cognitive architects.**
