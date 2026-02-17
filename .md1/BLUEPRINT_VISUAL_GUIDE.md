# 🎨 Blueprint Architecture - Visual Guide

## 🏗️ The Complete Three-Builder System

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         USER REQUEST LAYER                                   │
│  "Show high-risk borrowers in retail segment with declining credit scores"  │
└─────────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                      BUILDER REGISTRY (Decoupling Point)                     │
│  ┌────────────────────────────────────────────────────────────────────┐     │
│  │  BlueprintBuilderRegistry                                           │     │
│  │  {                                                                  │     │
│  │    "domain_expert": DomainExpertBuilder,  ← Industry Intelligence  │     │
│  │    "report": ReportBuilder,               ← Metric Intelligence    │     │
│  │    "analysis": AnalysisBuilder            ← Pattern Intelligence   │     │
│  │  }                                                                  │     │
│  └────────────────────────────────────────────────────────────────────┘     │
└─────────────────────────────────────────────────────────────────────────────┘
                                    │
                    ┌───────────────┼───────────────┐
                    ▼               ▼               ▼
        ┌──────────────────┐ ┌──────────────┐ ┌──────────────┐
        │ DOMAIN EXPERT    │ │ REPORT       │ │ ANALYSIS     │
        │ BUILDER          │ │ BUILDER      │ │ BUILDER      │
        │                  │ │              │ │              │
        │ Plugin 1         │ │ Plugin 2     │ │ Plugin 3     │
        │ (Independent)    │ │ (Independent)│ │ (Independent)│
        └──────────────────┘ └──────────────┘ └──────────────┘
                    │               │               │
                    └───────────────┼───────────────┘
                                    ▼
                            BLUEPRINT CREATED
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                         SHARED SERVICES (Stateless)                          │
│  ┌────────────────────────────────────────────────────────────────────┐     │
│  │  Schema Mapper                                                      │     │
│  │  - Works with ANY blueprint type                                   │     │
│  │  - 4 strategies: exact, semantic, type-based, fuzzy               │     │
│  └────────────────────────────────────────────────────────────────────┘     │
│                                    │                                         │
│                                    ▼                                         │
│  ┌────────────────────────────────────────────────────────────────────┐     │
│  │  Query Engine                                                       │     │
│  │  - Works with ANY mapped blueprint                                 │     │
│  │  - Generates SQL for PostgreSQL, MySQL                             │     │
│  └────────────────────────────────────────────────────────────────────┘     │
│                                    │                                         │
│                                    ▼                                         │
│  ┌────────────────────────────────────────────────────────────────────┐     │
│  │  Visualization Service                                              │     │
│  │  - Works with ALL builder outputs                                  │     │
│  │  - Charts, graphs, dashboards                                      │     │
│  └────────────────────────────────────────────────────────────────────┘     │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 🔄 Detailed Flow: Domain Expert → Report Builder

```
USER: "Show revenue growth by customer segment"
   │
   ▼
┌─────────────────────────────────────────────────────────────┐
│ STEP 1: Domain Expert Builder (Retail Industry)             │
│                                                              │
│ Input: Raw user intent                                      │
│                                                              │
│ Actions:                                                     │
│ ✓ Recognizes "revenue" → needs discount adjustments         │
│ ✓ Recognizes "customer segment" → needs RFM classification  │
│ ✓ Injects seasonality considerations                        │
│ ✓ Maps semantic entities:                                   │
│   - "revenue" → ["total_sales", "net_revenue", "amount"]    │
│   - "customer_segment" → ["segment", "customer_type"]       │
│                                                              │
│ Output: Enriched Intent                                     │
│ {                                                            │
│   "objective": "Revenue performance by segment",            │
│   "entities": {                                             │
│     "revenue": {                                            │
│       "semantic_mappings": ["total_sales", "net_revenue"],  │
│       "adjustments": ["discount", "tax", "returns"]         │
│     },                                                       │
│     "customer_segment": {                                   │
│       "semantic_mappings": ["segment", "customer_type"],    │
│       "classification": "RFM"                               │
│     }                                                        │
│   },                                                         │
│   "domain_constraints": {                                   │
│     "seasonality": true,                                    │
│     "time_range_required": true                             │
│   },                                                         │
│   "target_builder": "report"                                │
│ }                                                            │
└─────────────────────────────────────────────────────────────┘
   │
   ▼
┌─────────────────────────────────────────────────────────────┐
│ STEP 2: Report Builder (CFO Brain)                          │
│                                                              │
│ Input: Enriched Intent from Domain Expert                   │
│                                                              │
│ Actions:                                                     │
│ ✓ Designs metric intelligence                               │
│ ✓ Defines business calculations (MoM, YoY)                  │
│ ✓ Specifies segmentation strategy                           │
│ ✓ Creates schema-agnostic blueprint                         │
│                                                              │
│ Output: ReportBlueprint (Schema-Agnostic)                   │
│ {                                                            │
│   "blueprint_type": "report",                               │
│   "business_context": {                                     │
│     "objective": "Revenue performance by segment",          │
│     "domain": "sales",                                      │
│     "persona": "CFO"                                        │
│   },                                                         │
│   "intelligence_structure": {                               │
│     "metrics": [                                            │
│       {                                                      │
│         "name": "revenue",                                  │
│         "type": "monetary",                                 │
│         "aggregation": "sum"                                │
│       },                                                     │
│       {                                                      │
│         "name": "revenue_growth_mom",                       │
│         "type": "percentage_change",                        │
│         "comparison": "month_over_month"                    │
│       }                                                      │
│     ],                                                       │
│     "dimensions": [                                         │
│       {"name": "customer_segment", "type": "categorical"},  │
│       {"name": "time_period", "type": "temporal"}           │
│     ],                                                       │
│     "segmentation": {                                       │
│       "primary": "customer_segment",                        │
│       "time_dimension": "time_period"                       │
│     }                                                        │
│   }                                                          │
│ }                                                            │
└─────────────────────────────────────────────────────────────┘
   │
   ▼
┌─────────────────────────────────────────────────────────────┐
│ STEP 3: Schema Mapper (Late Binding)                        │
│                                                              │
│ Input: ReportBlueprint + Workspace Schema                      │
│                                                              │
│ Actions:                                                     │
│ ✓ Maps "revenue" → "sales.total_amount" (confidence: 0.95)  │
│ ✓ Maps "customer_segment" → "customers.segment_id" (0.90)   │
│ ✓ Maps "time_period" → "sales.sale_date" (0.98)             │
│                                                              │
│ Output: MappedBlueprint                                     │
│ {                                                            │
│   "blueprint": <ReportBlueprint>,                           │
│   "schema_mappings": [                                      │
│     {                                                        │
│       "concept": "revenue",                                 │
│       "table": "sales",                                     │
│       "column": "total_amount",                             │
│       "confidence": 0.95                                    │
│     },                                                       │
│     {                                                        │
│       "concept": "customer_segment",                        │
│       "table": "customers",                                 │
│       "column": "segment_id",                               │
│       "confidence": 0.90                                    │
│     }                                                        │
│   ],                                                         │
│   "mapping_confidence": 0.94                                │
│ }                                                            │
└─────────────────────────────────────────────────────────────┘
   │
   ▼
┌─────────────────────────────────────────────────────────────┐
│ STEP 4: Query Engine (SQL Generation)                       │
│                                                              │
│ Input: MappedBlueprint                                      │
│                                                              │
│ Actions:                                                     │
│ ✓ Generates optimized SQL                                   │
│ ✓ Applies database-specific syntax (PostgreSQL)             │
│ ✓ Adds security constraints                                 │
│                                                              │
│ Output: SQL Query                                           │
│ SELECT                                                       │
│   DATE_TRUNC('month', sales.sale_date) as time_period,      │
│   customers.segment_id as customer_segment,                 │
│   SUM(sales.total_amount) as revenue,                       │
│   LAG(SUM(sales.total_amount)) OVER (                       │
│     PARTITION BY customers.segment_id                       │
│     ORDER BY DATE_TRUNC('month', sales.sale_date)           │
│   ) as prev_month_revenue                                   │
│ FROM sales                                                   │
│ JOIN customers ON sales.customer_id = customers.customer_id │
│ GROUP BY                                                     │
│   DATE_TRUNC('month', sales.sale_date),                     │
│   customers.segment_id                                      │
│ ORDER BY time_period, customer_segment                      │
└─────────────────────────────────────────────────────────────┘
   │
   ▼
┌─────────────────────────────────────────────────────────────┐
│ STEP 5: Execution & Visualization                           │
│                                                              │
│ ✓ Execute SQL safely (read-only, timeouts, row limits)      │
│ ✓ Generate visualizations (line chart, bar chart)           │
│ ✓ Create executive summary                                  │
│ ✓ Return results to user                                    │
└─────────────────────────────────────────────────────────────┘
```

---

## 🔍 Detailed Flow: Domain Expert → Analysis Builder

```
USER: "Alert me when invoice amounts are unusual"
   │
   ▼
┌─────────────────────────────────────────────────────────────┐
│ STEP 1: Domain Expert Builder (Finance/Accounting)          │
│                                                              │
│ Input: Raw user intent                                      │
│                                                              │
│ Actions:                                                     │
│ ✓ Recognizes "unusual" → anomaly detection needed           │
│ ✓ Injects fraud detection patterns                          │
│ ✓ Adds compliance requirements                              │
│ ✓ Maps semantic entities:                                   │
│   - "invoice" → ["invoice", "transaction", "bill"]          │
│   - "amount" → ["total", "amount", "invoice_total"]         │
│                                                              │
│ Output: Enriched Intent                                     │
│ {                                                            │
│   "objective": "Detect unusual invoice amounts",            │
│   "entities": {                                             │
│     "invoice_amount": {                                     │
│       "semantic_mappings": ["amount", "total"],             │
│       "risk_factors": ["fraud", "error"]                    │
│     }                                                        │
│   },                                                         │
│   "domain_constraints": {                                   │
│     "fraud_detection": true,                                │
│     "compliance_check": true                                │
│   },                                                         │
│   "target_builder": "analysis"                              │
│ }                                                            │
└─────────────────────────────────────────────────────────────┘
   │
   ▼
┌─────────────────────────────────────────────────────────────┐
│ STEP 2: Analysis Builder (Risk Officer Brain)               │
│                                                              │
│ Input: Enriched Intent from Domain Expert                   │
│                                                              │
│ Actions:                                                     │
│ ✓ Chooses detection strategy (Z-score)                      │
│ ✓ Defines baseline (last 90 days)                           │
│ ✓ Classifies risk levels                                    │
│ ✓ Creates schema-agnostic blueprint                         │
│                                                              │
│ Output: AnalysisBlueprint (Schema-Agnostic)                 │
│ {                                                            │
│   "blueprint_type": "analysis",                             │
│   "business_context": {                                     │
│     "objective": "Detect unusual invoice amounts",          │
│     "domain": "risk",                                       │
│     "persona": "Risk Officer"                               │
│   },                                                         │
│   "intelligence_structure": {                               │
│     "metrics": [                                            │
│       {"name": "invoice_amount", "type": "monetary"}        │
│     ],                                                       │
│     "dimensions": [                                         │
│       {"name": "vendor", "type": "categorical"},            │
│       {"name": "invoice_date", "type": "temporal"}          │
│     ]                                                        │
│   },                                                         │
│   "detection_strategy": {                                   │
│     "method": "z_score",                                    │
│     "baseline": {                                           │
│       "type": "historical_average",                         │
│       "period": "last_90_days"                              │
│     },                                                       │
│     "sensitivity": "high",                                  │
│     "confidence_threshold": 0.99                            │
│   },                                                         │
│   "risk_classification": {                                  │
│     "levels": ["critical", "high", "medium", "low"],        │
│     "factors": [...]                                        │
│   }                                                          │
│ }                                                            │
└─────────────────────────────────────────────────────────────┘
   │
   ▼
┌─────────────────────────────────────────────────────────────┐
│ STEP 3: Schema Mapper → Query Engine → Execution            │
│ (Same process as Report Builder)                            │
│                                                              │
│ Output: Z-Score SQL Query                                   │
│ WITH stats AS (                                             │
│   SELECT                                                     │
│     AVG(amount) as mean_value,                              │
│     STDDEV(amount) as std_dev                               │
│   FROM invoices                                             │
│ ),                                                           │
│ scored_data AS (                                            │
│   SELECT                                                     │
│     *,                                                       │
│     ABS((amount - stats.mean_value) /                       │
│         NULLIF(stats.std_dev, 0)) as z_score                │
│   FROM invoices                                             │
│   CROSS JOIN stats                                          │
│ )                                                            │
│ SELECT * FROM scored_data                                   │
│ WHERE z_score > 2.97                                        │
│ ORDER BY z_score DESC                                       │
└─────────────────────────────────────────────────────────────┘
```

---

## 🔌 Plugin Architecture Visualization

```
┌─────────────────────────────────────────────────────────────┐
│              BLUEPRINT BUILDER REGISTRY                      │
│  (Central Discovery & Management)                           │
│                                                              │
│  register("domain_expert", DomainExpertBuilder)             │
│  register("report", ReportBuilder)                          │
│  register("analysis", AnalysisBuilder)                      │
│  register("forecast", ForecastBuilder)  ← Can add anytime   │
│                                                              │
│  unregister("analysis")  ← Can remove safely                │
└─────────────────────────────────────────────────────────────┘
                            │
        ┌───────────────────┼───────────────────┬──────────────┐
        ▼                   ▼                   ▼              ▼
┌──────────────┐    ┌──────────────┐    ┌──────────────┐  ┌─────────┐
│ Domain Expert│    │    Report    │    │   Analysis   │  │ Forecast│
│   Builder    │    │   Builder    │    │   Builder    │  │ Builder │
│              │    │              │    │              │  │         │
│ ✓ Independent│    │ ✓ Independent│    │ ✓ Independent│  │✓ Plugin │
│ ✓ Pluggable  │    │ ✓ Pluggable  │    │ ✓ Pluggable  │  │✓ Future │
│ ✓ Removable  │    │ ✓ Removable  │    │ ✓ Removable  │  │         │
│              │    │              │    │              │  │         │
│ File:        │    │ File:        │    │ File:        │  │File:    │
│ domain_      │    │ report_      │    │ analysis_    │  │forecast_│
│ expert_      │    │ builder.py   │    │ builder.py   │  │builder  │
│ builder.py   │    │              │    │              │  │.py      │
└──────────────┘    └──────────────┘    └──────────────┘  └─────────┘
        │                   │                   │              │
        └───────────────────┼───────────────────┴──────────────┘
                            ▼
                    All implement:
                    BlueprintBuilder interface
                    
                    async def create_blueprint(
                        context: BuilderContext
                    ) -> Blueprint
```

---

## 📊 Data Flow Diagram

```
┌─────────┐
│  USER   │
└────┬────┘
     │
     ▼
┌─────────────────────────────────────────────────────────────┐
│  "Show revenue growth by customer segment"                  │
└─────────────────────────────────────────────────────────────┘
     │
     ▼
┌─────────────────────────────────────────────────────────────┐
│  Domain Expert Builder (Retail)                             │
│  ┌────────────────────────────────────────────────────┐     │
│  │ Enriched Intent                                     │     │
│  │ - Semantic mappings                                 │     │
│  │ - Domain constraints                                │     │
│  │ - Safety guardrails                                 │     │
│  └────────────────────────────────────────────────────┘     │
└─────────────────────────────────────────────────────────────┘
     │
     ▼
┌─────────────────────────────────────────────────────────────┐
│  Report Builder                                             │
│  ┌────────────────────────────────────────────────────┐     │
│  │ ReportBlueprint (Schema-Agnostic)                  │     │
│  │ - Metrics: [revenue, revenue_growth_mom]           │     │
│  │ - Dimensions: [customer_segment, time_period]      │     │
│  │ - Segmentation: primary=customer_segment           │     │
│  └────────────────────────────────────────────────────┘     │
└─────────────────────────────────────────────────────────────┘
     │
     ▼
┌─────────────────────────────────────────────────────────────┐
│  Schema Mapper                                              │
│  ┌────────────────────────────────────────────────────┐     │
│  │ MappedBlueprint                                     │     │
│  │ - revenue → sales.total_amount (0.95)              │     │
│  │ - customer_segment → customers.segment_id (0.90)   │     │
│  │ - time_period → sales.sale_date (0.98)             │     │
│  └────────────────────────────────────────────────────┘     │
└─────────────────────────────────────────────────────────────┘
     │
     ▼
┌─────────────────────────────────────────────────────────────┐
│  Query Engine                                               │
│  ┌────────────────────────────────────────────────────┐     │
│  │ SQL Query (PostgreSQL)                              │     │
│  │ SELECT                                              │     │
│  │   DATE_TRUNC('month', sale_date),                  │     │
│  │   segment_id,                                       │     │
│  │   SUM(total_amount),                                │     │
│  │   LAG(SUM(total_amount)) OVER (...)                │     │
│  │ FROM sales JOIN customers ...                       │     │
│  └────────────────────────────────────────────────────┘     │
└─────────────────────────────────────────────────────────────┘
     │
     ▼
┌─────────────────────────────────────────────────────────────┐
│  Execution Layer                                            │
│  ┌────────────────────────────────────────────────────┐     │
│  │ Results                                             │     │
│  │ - Data rows                                         │     │
│  │ - Execution metadata                                │     │
│  └────────────────────────────────────────────────────┘     │
└─────────────────────────────────────────────────────────────┘
     │
     ▼
┌─────────────────────────────────────────────────────────────┐
│  Visualization Service                                      │
│  ┌────────────────────────────────────────────────────┐     │
│  │ Charts & Dashboards                                 │     │
│  │ - Line chart (time series)                          │     │
│  │ - Bar chart (comparison)                            │     │
│  │ - Executive summary                                 │     │
│  └────────────────────────────────────────────────────┘     │
└─────────────────────────────────────────────────────────────┘
     │
     ▼
┌─────────┐
│  USER   │
└─────────┘
```

---

## 🎯 Key Takeaways

1. **Three Independent Builders:**
   - Domain Expert (Industry Intelligence)
   - Report (Metric Intelligence)
   - Analysis (Pattern Intelligence)

2. **Complete Decoupling:**
   - Each builder is a plugin
   - Can add/remove without affecting others
   - Registry pattern for discovery

3. **Shared Services:**
   - Schema Mapper (works with all)
   - Query Engine (works with all)
   - Visualization (works with all)

4. **Schema-Agnostic:**
   - Blueprints don't know about actual tables/columns
   - Late binding via Schema Mapper
   - Portable across workspaces

5. **Industry Intelligence:**
   - Domain Expert adds semantic enrichment
   - Industry-specific constraints
   - Regulatory compliance

---

**Status:** ✅ Architecture Complete & Fully Documented
**Next:** Implement the three builders
**Pattern:** Plugin-based, fully decoupled, enterprise-grade
