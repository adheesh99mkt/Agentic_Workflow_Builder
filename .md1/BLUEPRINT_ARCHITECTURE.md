# 🏗️ Blueprint Architecture - Cognitive Architects Paradigm

## 🎯 Vision: From "Query Writers" to "Cognitive Architects"

### The Paradigm Shift

**Current Implementation (Query Writers):**
- Agents directly generate SQL queries
- Business logic mixed with database syntax
- Schema-aware from the start
- Tightly coupled to specific table/column names

**New Specification (Cognitive Architects):**
- Agents design Intelligence Blueprints
- Business logic completely decoupled from database
- Schema-agnostic until final mapping
- Think like domain experts (CFO, Risk Officer, etc.)

---

## 📐 The Blueprint Model

### Core Philosophy

```
┌─────────────────────────────────────────────────────────────┐
│  DOMAIN EXPERT LAYER (Business Intelligence)                │
│  ┌────────────────┐  ┌────────────────┐                     │
│  │ Report Builder │  │Analysis Builder│                     │
│  │ (Metric King)  │  │ (Pattern King) │                     │
│  └────────────────┘  └────────────────┘                     │
│         │                     │                              │
│         ▼                     ▼                              │
│  ┌──────────────────────────────────────┐                   │
│  │    INTELLIGENCE BLUEPRINT            │                   │
│  │  (Schema-Agnostic Specification)     │                   │
│  └──────────────────────────────────────┘                   │
└─────────────────────────────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│  MAPPING LAYER (Late Binding)                                │
│  ┌──────────────────────────────────────┐                   │
│  │      Schema Mapper                   │                   │
│  │  (Blueprint → Actual Schema)         │                   │
│  └──────────────────────────────────────┘                   │
└─────────────────────────────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│  EXECUTION LAYER (SQL Generation)                            │
│  ┌──────────────────────────────────────┐                   │
│  │   Query Generation Engine            │                   │
│  │  (Blueprint + Schema → SQL)          │                   │
│  └──────────────────────────────────────┘                   │
└─────────────────────────────────────────────────────────────┘
```

---

## 📋 Unified Blueprint Schema Standard

### Blueprint Structure

```json
{
  "blueprint_version": "1.0",
  "blueprint_type": "report | analysis",
  "created_at": "ISO8601",
  "created_by": "agent_type",
  
  "business_context": {
    "objective": "What the business wants to know",
    "domain": "finance | sales | operations | risk | compliance",
    "persona": "CFO | Risk Officer | Sales Manager | Analyst",
    "time_sensitivity": "real-time | daily | weekly | monthly"
  },
  
  "intelligence_structure": {
    "metrics": [
      {
        "name": "revenue_growth_mom",
        "type": "percentage_change",
        "base_metric": "revenue",
        "comparison": "month_over_month",
        "aggregation": "sum"
      }
    ],
    "dimensions": [
      {
        "name": "customer_segment",
        "type": "categorical",
        "hierarchy": ["region", "segment", "customer"]
      }
    ],
    "filters": [
      {
        "dimension": "time_period",
        "operator": "last_n_periods",
        "value": 12,
        "unit": "months"
      }
    ],
    "segmentation": {
      "primary": "customer_segment",
      "secondary": "product_category"
    }
  },
  
  "detection_strategy": {
    "method": "z_score | moving_average | threshold | pattern",
    "baseline": {
      "type": "historical_average | industry_benchmark",
      "period": "last_90_days",
      "exclude_anomalies": true
    },
    "sensitivity": "high | medium | low",
    "confidence_threshold": 0.95
  },
  
  "risk_classification": {
    "levels": ["critical", "high", "medium", "low"],
    "factors": [
      {
        "name": "deviation_magnitude",
        "weight": 0.4
      },
      {
        "name": "business_impact",
        "weight": 0.6
      }
    ]
  },
  
  "output_specification": {
    "primary_view": "time_series | comparison | distribution",
    "visualizations": ["line_chart", "bar_chart", "heatmap"],
    "summary_level": "executive | detailed | technical",
    "alerts": {
      "enabled": true,
      "channels": ["email", "dashboard"],
      "conditions": ["threshold_breach", "anomaly_detected"]
    }
  }
}
```

---

## 🎨 Report Builder (Metric Intelligence)

### Role: The "CFO Brain"

**Responsibilities:**
1. Design metric intelligence (not write SQL)
2. Define business calculations (MoM, YoY, etc.)
3. Specify segmentation strategy
4. Determine comparison logic

### Example: Revenue Analysis

**User Request:** "Show me revenue growth by customer segment"

**Current (Query Writer):**
```python
# Directly generates SQL
SELECT 
  customer_segment,
  SUM(revenue) as total_revenue,
  LAG(SUM(revenue)) OVER (PARTITION BY customer_segment ORDER BY month) as prev_month
FROM sales
GROUP BY customer_segment, month
```

**New (Cognitive Architect):**
```json
{
  "blueprint_type": "report",
  "business_context": {
    "objective": "Understand revenue performance across customer segments",
    "domain": "finance",
    "persona": "CFO"
  },
  "intelligence_structure": {
    "metrics": [
      {
        "name": "revenue",
        "type": "monetary",
        "aggregation": "sum",
        "business_meaning": "Total sales value"
      },
      {
        "name": "revenue_growth_mom",
        "type": "percentage_change",
        "base_metric": "revenue",
        "comparison": "month_over_month"
      }
    ],
    "dimensions": [
      {
        "name": "customer_segment",
        "type": "categorical",
        "business_meaning": "Customer classification"
      },
      {
        "name": "time_period",
        "type": "temporal",
        "granularity": "month"
      }
    ],
    "segmentation": {
      "primary": "customer_segment",
      "time_dimension": "month"
    }
  }
}
```

**Key Difference:** The blueprint doesn't know about `sales` table or `customer_segment` column. It knows about the **business concept** of customer segmentation.

---

## 🔍 Analysis Builder (Pattern King)

### Role: The "Risk Officer Brain"

**Responsibilities:**
1. Choose detection strategy (not write WHERE clauses)
2. Define baseline semantically
3. Classify risk levels
4. Design pattern recognition

### Example: Anomaly Detection

**User Request:** "Alert me when invoice amounts are unusual"

**Current (Query Writer):**
```python
# Directly generates SQL with hardcoded logic
SELECT *
FROM invoices
WHERE amount > (SELECT AVG(amount) + 3 * STDDEV(amount) FROM invoices)
```

**New (Cognitive Architect):**
```json
{
  "blueprint_type": "analysis",
  "business_context": {
    "objective": "Detect unusual invoice amounts for fraud prevention",
    "domain": "risk",
    "persona": "Risk Officer"
  },
  "intelligence_structure": {
    "metrics": [
      {
        "name": "invoice_amount",
        "type": "monetary",
        "business_meaning": "Transaction value"
      }
    ],
    "dimensions": [
      {
        "name": "vendor",
        "type": "categorical"
      },
      {
        "name": "invoice_date",
        "type": "temporal"
      }
    ]
  },
  "detection_strategy": {
    "method": "z_score",
    "baseline": {
      "type": "historical_average",
      "period": "last_90_days",
      "exclude_anomalies": true,
      "segmentation": "by_vendor"
    },
    "sensitivity": "high",
    "confidence_threshold": 0.99
  },
  "risk_classification": {
    "levels": ["critical", "high", "medium", "low"],
    "factors": [
      {
        "name": "deviation_magnitude",
        "weight": 0.3,
        "thresholds": {
          "critical": "> 5 std_dev",
          "high": "> 3 std_dev",
          "medium": "> 2 std_dev"
        }
      },
      {
        "name": "amount_size",
        "weight": 0.4,
        "thresholds": {
          "critical": "> $100,000",
          "high": "> $50,000",
          "medium": "> $10,000"
        }
      },
      {
        "name": "vendor_history",
        "weight": 0.3,
        "thresholds": {
          "critical": "new_vendor",
          "high": "< 3_months",
          "medium": "< 6_months"
        }
      }
    ]
  }
}
```

**Key Difference:** The blueprint defines the **detection philosophy** without knowing if the table is called `invoices` or `transactions`, or if the column is `amount` or `total_value`.

---

## 🗺️ Schema Mapper (Late Binding)

### Role: The "Translator"

**Responsibilities:**
1. Map business concepts to actual schema
2. Resolve semantic matches
3. Handle schema variations
4. Validate mapping completeness

### Mapping Process

```python
class SchemaMapper:
    def map_blueprint_to_schema(
        self,
        blueprint: Blueprint,
        workspace_schema: Dict[str, Any]
    ) -> MappedBlueprint:
        """
        Maps business concepts to actual database schema
        
        Example:
        - "revenue" → "total_amount" or "sales_value"
        - "customer_segment" → "customer_type" or "segment_id"
        - "invoice_date" → "created_at" or "invoice_timestamp"
        """
        
        mapping = {}
        
        for metric in blueprint.intelligence_structure.metrics:
            # Use semantic matching (LLM or rules)
            actual_column = self._find_best_match(
                concept=metric.name,
                schema=workspace_schema,
                type_hint=metric.type
            )
            mapping[metric.name] = actual_column
        
        for dimension in blueprint.intelligence_structure.dimensions:
            actual_column = self._find_best_match(
                concept=dimension.name,
                schema=workspace_schema,
                type_hint=dimension.type
            )
            mapping[dimension.name] = actual_column
        
        return MappedBlueprint(
            blueprint=blueprint,
            schema_mapping=mapping,
            confidence_scores=self._calculate_confidence(mapping)
        )
```

---

## ⚙️ Query Generation Engine

### Role: The "SQL Expert"

**Responsibilities:**
1. Convert blueprint + mapping to SQL
2. Apply database-specific optimizations
3. Handle dialect differences
4. Ensure security constraints

### Generation Process

```python
class QueryGenerationEngine:
    def generate_sql(
        self,
        mapped_blueprint: MappedBlueprint,
        db_type: str
    ) -> str:
        """
        Generates optimized SQL from mapped blueprint
        """
        
        if mapped_blueprint.blueprint_type == "report":
            return self._generate_report_sql(mapped_blueprint, db_type)
        elif mapped_blueprint.blueprint_type == "analysis":
            return self._generate_analysis_sql(mapped_blueprint, db_type)
    
    def _generate_report_sql(
        self,
        mapped_blueprint: MappedBlueprint,
        db_type: str
    ) -> str:
        """
        Example: Revenue growth by segment
        
        Blueprint says: "revenue_growth_mom by customer_segment"
        Mapping says: revenue → total_amount, customer_segment → segment_id
        
        Generates:
        SELECT 
          segment_id,
          SUM(total_amount) as revenue,
          LAG(SUM(total_amount)) OVER (
            PARTITION BY segment_id 
            ORDER BY DATE_TRUNC('month', order_date)
          ) as prev_month_revenue,
          ((SUM(total_amount) - LAG(SUM(total_amount)) OVER (...)) / 
           LAG(SUM(total_amount)) OVER (...)) * 100 as growth_pct
        FROM orders
        GROUP BY segment_id, DATE_TRUNC('month', order_date)
        ORDER BY segment_id, DATE_TRUNC('month', order_date)
        """
        pass
```

---

## 🔄 Complete Flow Example

### User Request
"Alert me when revenue drops more than 20% compared to last month"

### Step 1: Analysis Builder Creates Blueprint

```json
{
  "blueprint_type": "analysis",
  "business_context": {
    "objective": "Detect significant revenue drops for early intervention",
    "domain": "finance",
    "persona": "CFO",
    "time_sensitivity": "daily"
  },
  "intelligence_structure": {
    "metrics": [
      {
        "name": "revenue",
        "type": "monetary",
        "aggregation": "sum"
      },
      {
        "name": "revenue_change_mom",
        "type": "percentage_change",
        "base_metric": "revenue",
        "comparison": "month_over_month"
      }
    ],
    "dimensions": [
      {
        "name": "time_period",
        "type": "temporal",
        "granularity": "month"
      }
    ]
  },
  "detection_strategy": {
    "method": "threshold",
    "baseline": {
      "type": "previous_period",
      "period": "last_month"
    },
    "sensitivity": "high",
    "threshold": {
      "operator": "less_than",
      "value": -20,
      "unit": "percent"
    }
  },
  "risk_classification": {
    "levels": ["critical"],
    "factors": [
      {
        "name": "revenue_drop",
        "weight": 1.0,
        "thresholds": {
          "critical": "< -20%"
        }
      }
    ]
  }
}
```

### Step 2: Schema Mapper Maps to Actual Schema

```json
{
  "schema_mapping": {
    "revenue": {
      "table": "sales",
      "column": "total_amount",
      "confidence": 0.95
    },
    "time_period": {
      "table": "sales",
      "column": "sale_date",
      "confidence": 0.98
    }
  }
}
```

### Step 3: Query Engine Generates SQL

```sql
WITH monthly_revenue AS (
  SELECT 
    DATE_TRUNC('month', sale_date) as month,
    SUM(total_amount) as revenue
  FROM sales
  WHERE sale_date >= CURRENT_DATE - INTERVAL '2 months'
  GROUP BY DATE_TRUNC('month', sale_date)
),
revenue_changes AS (
  SELECT 
    month,
    revenue,
    LAG(revenue) OVER (ORDER BY month) as prev_month_revenue,
    ((revenue - LAG(revenue) OVER (ORDER BY month)) / 
     LAG(revenue) OVER (ORDER BY month)) * 100 as change_pct
  FROM monthly_revenue
)
SELECT *
FROM revenue_changes
WHERE change_pct < -20
ORDER BY month DESC;
```

---

## 🎯 Benefits of Blueprint Architecture

### 1. **Portability**
- Same blueprint works across different schemas
- "Revenue by segment" works whether table is `sales`, `orders`, or `transactions`

### 2. **Maintainability**
- Business logic separate from database structure
- Schema changes don't break blueprints
- Only mapping layer needs updates

### 3. **Intelligence**
- Agents think like domain experts
- Focus on "what" not "how"
- Reusable patterns across workspaces

### 4. **Testability**
- Test business logic independently
- Mock schema mappings
- Validate SQL generation separately

### 5. **Scalability**
- Add new detection strategies without changing agents
- Support multiple databases easily
- Extend with new blueprint types

---

## 📦 Implementation Roadmap

### Phase 1: Core Blueprint System (Week 1)
1. Define Blueprint schema (Pydantic models)
2. Create Blueprint base classes
3. Implement Schema Mapper
4. Build Query Generation Engine

### Phase 2: Refactor Agents (Week 2)
1. Convert ReportAgentEngine to ReportBuilder
2. Convert AnalysisAgentEngine to AnalysisBuilder
3. Update agent workflows to use blueprints
4. Maintain backward compatibility

### Phase 3: Advanced Features (Week 3)
1. Add blueprint versioning
2. Implement blueprint templates
3. Create blueprint validation
4. Add blueprint optimization

### Phase 4: Testing & Documentation (Week 4)
1. Unit tests for all components
2. Integration tests
3. Documentation
4. Migration guide

---

## 🚀 Next Steps

1. **Create Blueprint Models** (`backend/blueprints/models.py`)
2. **Implement Schema Mapper** (`backend/blueprints/mapper.py`)
3. **Build Query Engine** (`backend/blueprints/query_engine.py`)
4. **Refactor Agents** (`backend/agents/report_builder.py`, `backend/agents/analysis_builder.py`)
5. **Update API** to support blueprint-based workflows

---

**Status:** Architecture designed, ready for implementation
**Estimated Time:** 3-4 weeks for complete transition
**Impact:** Transformational - from Query Writers to Cognitive Architects
