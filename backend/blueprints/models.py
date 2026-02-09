"""
Blueprint Models - Schema-Agnostic Intelligence Specifications

These models define the "Intelligence Structure" that agents create,
completely decoupled from actual database schemas.
"""

from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional, Literal
from datetime import datetime
from enum import Enum


class DomainType(str, Enum):
    """Business domains"""
    FINANCE = "finance"
    SALES = "sales"
    OPERATIONS = "operations"
    RISK = "risk"
    COMPLIANCE = "compliance"
    MARKETING = "marketing"
    HR = "hr"
    SUPPLY_CHAIN = "supply_chain"


class PersonaType(str, Enum):
    """Business personas"""
    CFO = "CFO"
    RISK_OFFICER = "Risk Officer"
    SALES_MANAGER = "Sales Manager"
    OPERATIONS_MANAGER = "Operations Manager"
    ANALYST = "Analyst"
    COMPLIANCE_OFFICER = "Compliance Officer"
    EXECUTIVE = "Executive"


class MetricType(str, Enum):
    """Types of metrics"""
    MONETARY = "monetary"
    PERCENTAGE = "percentage"
    COUNT = "count"
    RATIO = "ratio"
    PERCENTAGE_CHANGE = "percentage_change"
    ABSOLUTE_CHANGE = "absolute_change"
    AVERAGE = "average"
    MEDIAN = "median"
    DISTRIBUTION = "distribution"


class DimensionType(str, Enum):
    """Types of dimensions"""
    CATEGORICAL = "categorical"
    TEMPORAL = "temporal"
    GEOGRAPHICAL = "geographical"
    HIERARCHICAL = "hierarchical"
    NUMERICAL = "numerical"


class AggregationType(str, Enum):
    """Aggregation methods"""
    SUM = "sum"
    AVG = "average"
    COUNT = "count"
    MIN = "minimum"
    MAX = "maximum"
    MEDIAN = "median"
    STDDEV = "standard_deviation"
    VARIANCE = "variance"


class ComparisonType(str, Enum):
    """Comparison methods"""
    MONTH_OVER_MONTH = "month_over_month"
    YEAR_OVER_YEAR = "year_over_year"
    QUARTER_OVER_QUARTER = "quarter_over_quarter"
    WEEK_OVER_WEEK = "week_over_week"
    DAY_OVER_DAY = "day_over_day"
    VS_BASELINE = "vs_baseline"
    VS_TARGET = "vs_target"


class DetectionMethod(str, Enum):
    """Anomaly detection methods"""
    Z_SCORE = "z_score"
    MOVING_AVERAGE = "moving_average"
    THRESHOLD = "threshold"
    PATTERN = "pattern"
    ISOLATION_FOREST = "isolation_forest"
    ARIMA = "arima"


class BaselineType(str, Enum):
    """Baseline calculation types"""
    HISTORICAL_AVERAGE = "historical_average"
    INDUSTRY_BENCHMARK = "industry_benchmark"
    PREVIOUS_PERIOD = "previous_period"
    ROLLING_AVERAGE = "rolling_average"
    SEASONAL_AVERAGE = "seasonal_average"


class SensitivityLevel(str, Enum):
    """Detection sensitivity"""
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class RiskLevel(str, Enum):
    """Risk classification levels"""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


# ============ Core Blueprint Components ============


class BusinessContext(BaseModel):
    """
    Business context for the intelligence blueprint
    Describes WHAT the business wants, not HOW to get it
    """
    objective: str = Field(..., description="What the business wants to know")
    domain: DomainType = Field(..., description="Business domain")
    persona: PersonaType = Field(..., description="Who is asking")
    time_sensitivity: Literal["real-time", "daily", "weekly", "monthly"] = Field(
        default="daily",
        description="How often this needs to be checked"
    )
    business_impact: Literal["high", "medium", "low"] = Field(
        default="medium",
        description="Impact on business decisions"
    )


class Metric(BaseModel):
    """
    A business metric (schema-agnostic)
    Example: "revenue", "customer_count", "conversion_rate"
    """
    name: str = Field(..., description="Semantic name of the metric")
    type: MetricType = Field(..., description="Type of metric")
    aggregation: Optional[AggregationType] = Field(None, description="How to aggregate")
    base_metric: Optional[str] = Field(None, description="Base metric for derived metrics")
    comparison: Optional[ComparisonType] = Field(None, description="Comparison method")
    business_meaning: str = Field(..., description="What this metric represents in business terms")
    unit: Optional[str] = Field(None, description="Unit of measurement (USD, %, count)")


class Dimension(BaseModel):
    """
    A business dimension (schema-agnostic)
    Example: "customer_segment", "product_category", "time_period"
    """
    name: str = Field(..., description="Semantic name of the dimension")
    type: DimensionType = Field(..., description="Type of dimension")
    business_meaning: str = Field(..., description="What this dimension represents")
    hierarchy: Optional[List[str]] = Field(None, description="Hierarchical levels")
    granularity: Optional[str] = Field(None, description="Level of detail (day, month, year)")


class Filter(BaseModel):
    """
    A business filter (schema-agnostic)
    Example: "last 90 days", "active customers only"
    """
    dimension: str = Field(..., description="Dimension to filter on")
    operator: Literal["equals", "not_equals", "greater_than", "less_than", "in", "not_in", "between", "last_n_periods"] = Field(
        ...,
        description="Filter operator"
    )
    value: Any = Field(..., description="Filter value")
    unit: Optional[str] = Field(None, description="Unit for time-based filters")


class Segmentation(BaseModel):
    """
    How to segment the analysis
    """
    primary: str = Field(..., description="Primary segmentation dimension")
    secondary: Optional[str] = Field(None, description="Secondary segmentation")
    time_dimension: Optional[str] = Field(None, description="Time dimension for trending")


class IntelligenceStructure(BaseModel):
    """
    The core intelligence structure - what metrics, dimensions, and filters
    This is completely schema-agnostic
    """
    metrics: List[Metric] = Field(..., description="Business metrics to calculate")
    dimensions: List[Dimension] = Field(..., description="Business dimensions")
    filters: List[Filter] = Field(default_factory=list, description="Business filters")
    segmentation: Optional[Segmentation] = Field(None, description="Segmentation strategy")


class Baseline(BaseModel):
    """
    Baseline definition for anomaly detection
    """
    type: BaselineType = Field(..., description="How to calculate baseline")
    period: str = Field(..., description="Time period for baseline (e.g., 'last_90_days')")
    exclude_anomalies: bool = Field(default=True, description="Exclude anomalies from baseline")
    segmentation: Optional[str] = Field(None, description="Segment baseline by dimension")


class Threshold(BaseModel):
    """
    Threshold definition
    """
    operator: Literal["greater_than", "less_than", "equals", "between"] = Field(..., description="Comparison operator")
    value: float = Field(..., description="Threshold value")
    unit: str = Field(..., description="Unit (percent, absolute, std_dev)")


class DetectionStrategy(BaseModel):
    """
    Strategy for anomaly/pattern detection
    This defines HOW to detect, not WHAT SQL to write
    """
    method: DetectionMethod = Field(..., description="Detection method")
    baseline: Baseline = Field(..., description="Baseline calculation")
    sensitivity: SensitivityLevel = Field(default=SensitivityLevel.MEDIUM, description="Detection sensitivity")
    confidence_threshold: float = Field(default=0.95, description="Confidence level (0-1)")
    threshold: Optional[Threshold] = Field(None, description="Explicit threshold if using threshold method")


class RiskFactor(BaseModel):
    """
    A factor contributing to risk score
    """
    name: str = Field(..., description="Factor name")
    weight: float = Field(..., description="Weight in risk calculation (0-1)")
    thresholds: Dict[RiskLevel, str] = Field(..., description="Thresholds for each risk level")


class RiskClassification(BaseModel):
    """
    How to classify risk levels
    """
    levels: List[RiskLevel] = Field(..., description="Risk levels to use")
    factors: List[RiskFactor] = Field(..., description="Factors contributing to risk")
    aggregation_method: Literal["weighted_sum", "max", "min", "average"] = Field(
        default="weighted_sum",
        description="How to combine factors"
    )


class OutputSpecification(BaseModel):
    """
    How to present the output
    """
    primary_view: Literal["time_series", "comparison", "distribution", "ranking", "heatmap"] = Field(
        ...,
        description="Primary visualization type"
    )
    visualizations: List[str] = Field(..., description="Suggested chart types")
    summary_level: Literal["executive", "detailed", "technical"] = Field(
        default="detailed",
        description="Level of detail in summary"
    )
    alerts: Optional[Dict[str, Any]] = Field(None, description="Alert configuration")


# ============ Main Blueprint Classes ============


class Blueprint(BaseModel):
    """
    Base Blueprint - The Intelligence Structure
    
    This is what agents create instead of SQL queries.
    It's completely schema-agnostic and represents business intelligence.
    """
    blueprint_version: str = Field(default="1.0", description="Blueprint schema version")
    blueprint_type: Literal["report", "analysis", "domain_expert"] = Field(..., description="Type of blueprint")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Creation timestamp")
    created_by: str = Field(..., description="Agent that created this blueprint")
    
    business_context: BusinessContext = Field(..., description="Business context")
    intelligence_structure: IntelligenceStructure = Field(..., description="Intelligence structure")
    output_specification: OutputSpecification = Field(..., description="Output specification")
    
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")


class ReportBlueprint(Blueprint):
    """
    Report Blueprint - For Metric Intelligence
    
    Created by ReportBuilder (the "Chief Reporting Architect" / "CFO Brain")
    
    This builder is a super-senior reporting expert who understands:
    - Financial reports, operational reports, executive dashboards
    - Regulatory reports, performance summaries, KPI dashboards
    - Comparative analytics, segmented summaries
    
    It thinks like a CFO/BI Architect, not a query writer.
    """
    blueprint_type: Literal["report"] = "report"
    
    # Report-specific fields
    
    # Aggregation Intelligence
    aggregations: List[Dict[str, Any]] = Field(
        default_factory=list,
        description="Aggregation specifications with type and business meaning"
    )
    
    # Grouping & Segmentation
    grouping_dimensions: List[Dict[str, Any]] = Field(
        default_factory=list,
        description="Dimensions to group by with hierarchy and granularity"
    )
    
    # Time Intelligence
    time_definition: Dict[str, Any] = Field(
        default_factory=dict,
        description="Time granularity, range, and comparison periods"
    )
    
    # Comparison Logic
    comparison_periods: Optional[List[str]] = Field(
        None,
        description="Periods to compare (MoM, YoY, QoQ, etc.)"
    )
    comparisons: List[str] = Field(
        default_factory=list,
        description="Comparison types (month_over_month, year_over_year, etc.)"
    )
    
    # Ranking & Sorting
    ranking_logic: Optional[Dict[str, Any]] = Field(
        None,
        description="Ranking specification (order_by, direction, limit)"
    )
    
    # Trending
    trending_enabled: bool = Field(
        default=True,
        description="Include trending analysis"
    )
    
    # Benchmarking
    benchmarks: Optional[Dict[str, Any]] = Field(
        None,
        description="Benchmark comparisons (vs target, vs baseline, vs industry)"
    )
    
    # Visualization Guidance
    visualization_guidance: List[Dict[str, Any]] = Field(
        default_factory=list,
        description="Suggested visualizations with chart types and axes"
    )
    
    # Executive Intelligence
    executive_summary_level: Literal["executive", "detailed", "technical"] = Field(
        default="detailed",
        description="Level of detail for executive consumption"
    )


class AnalysisBlueprint(Blueprint):
    """
    Analysis Blueprint - For Pattern Intelligence
    
    Created by AnalysisBuilder (the "Chief Risk & Intelligence Architect" / "Risk Officer Brain")
    
    This builder is a super-senior detection expert who understands:
    - Anomaly detection, risk monitoring, fraud detection
    - Performance deviation, data quality validation
    - Behavioral analysis, trend break detection, pattern recognition
    
    It thinks like a Risk Officer/Data Scientist, not a query writer.
    """
    blueprint_type: Literal["analysis"] = "analysis"
    
    # Analysis-specific fields
    
    # Monitored Metric
    monitored_metric: Dict[str, Any] = Field(
        ...,
        description="Primary metric being monitored with type and business meaning"
    )
    
    # Baseline Definition
    baseline_definition: Dict[str, Any] = Field(
        ...,
        description="How to calculate baseline (type, period, exclusions, segmentation)"
    )
    
    # Detection Strategy
    detection_strategy: DetectionStrategy = Field(
        ...,
        description="Detection method and parameters"
    )
    
    # Threshold Logic
    threshold_logic: Dict[str, Any] = Field(
        ...,
        description="Threshold specification (type, value, unit, confidence)"
    )
    
    # Risk Classification
    risk_classification: RiskClassification = Field(
        ...,
        description="Risk level classification with factors and aggregation"
    )
    
    # Pattern Types
    pattern_types: List[str] = Field(
        default_factory=list,
        description="Pattern types to detect (spikes, drops, trends, etc.)"
    )
    
    # Monitoring Schedule
    monitoring_schedule: Dict[str, Any] = Field(
        default_factory=dict,
        description="Monitoring frequency, window, and execution time"
    )
    
    # Alerting Rules
    alerting_rules: Dict[str, Any] = Field(
        default_factory=dict,
        description="Alert channels, escalation, grouping, and suppression"
    )
    
    # Severity Levels
    severity_levels: List[RiskLevel] = Field(
        default_factory=lambda: [RiskLevel.CRITICAL, RiskLevel.HIGH, RiskLevel.MEDIUM, RiskLevel.LOW],
        description="Severity levels for classification"
    )
    
    # Correlation Analysis
    correlation_analysis: bool = Field(
        default=False,
        description="Include correlation analysis with other metrics"
    )
    
    # Multi-Factor Validation
    multi_factor_validation: bool = Field(
        default=False,
        description="Validate across multiple factors before alerting"
    )
    
    # Seasonal Adjustment
    seasonal_adjustment: bool = Field(
        default=False,
        description="Apply seasonal adjustment to baseline"
    )


# ============ Domain Expert Blueprint ============


class DomainConstraints(BaseModel):
    """
    Domain-specific constraints and considerations
    """
    mandatory_considerations: List[str] = Field(
        default_factory=list,
        description="Required business considerations (e.g., seasonality, discounts)"
    )
    risk_flags: List[str] = Field(
        default_factory=list,
        description="Risk patterns to watch for"
    )
    regulatory_requirements: List[str] = Field(
        default_factory=list,
        description="Compliance and regulatory requirements"
    )


class SemanticMapping(BaseModel):
    """
    Semantic entity mapping rules
    """
    entity_name: str = Field(..., description="Business entity name")
    possible_mappings: List[str] = Field(..., description="Possible schema names")
    priority_order: List[int] = Field(
        default_factory=list,
        description="Priority order for mappings"
    )


class EnrichmentRule(BaseModel):
    """
    Rules for enriching intent with domain knowledge
    """
    condition: str = Field(..., description="When to apply this rule")
    action: str = Field(..., description="What to add/modify")
    parameters: Dict[str, Any] = Field(default_factory=dict, description="Rule parameters")


class DomainExpertBlueprint(Blueprint):
    """
    Domain Expert Blueprint - Industry-Specific Intelligence
    
    Created by DomainExpertBuilder (Industry Specialist)
    Focuses on industry semantics, constraints, and enrichment
    
    This is NOT a final blueprint - it's an enriched intent
    that gets passed to Report or Analysis builders.
    """
    blueprint_type: Literal["domain_expert"] = "domain_expert"
    
    # Domain-specific fields
    organization_type: str = Field(..., description="Industry type (retail, banking, etc.)")
    specialization_scope: Dict[str, List[str]] = Field(
        ...,
        description="Core business entities, metrics, and patterns"
    )
    domain_constraints: DomainConstraints = Field(..., description="Domain constraints")
    semantic_mappings: List[SemanticMapping] = Field(
        default_factory=list,
        description="Semantic entity mappings"
    )
    enrichment_rules: List[EnrichmentRule] = Field(
        default_factory=list,
        description="Intent enrichment rules"
    )
    safety_guardrails: Dict[str, Any] = Field(
        default_factory=dict,
        description="Safety constraints"
    )
    
    # Enriched intent (to be passed to Report/Analysis builders)
    enriched_intent: Dict[str, Any] = Field(
        default_factory=dict,
        description="Domain-enriched business intent"
    )
    target_builder: Literal["report", "analysis"] = Field(
        ...,
        description="Which builder should receive this enriched intent"
    )


class DomainExpertConfig(BaseModel):
    """
    Configuration for a Domain Expert
    
    This is stored in the database and defines how a domain expert works.
    """
    expert_id: str = Field(..., description="Unique expert identifier")
    name: str = Field(..., description="Display name")
    organization_type: str = Field(..., description="Industry type")
    version: str = Field(default="1.0", description="Expert version")
    
    specialization_scope: Dict[str, List[str]] = Field(
        ...,
        description="Core entities, metrics, and patterns"
    )
    domain_constraints: Dict[str, List[str]] = Field(
        default_factory=dict,
        description="Mandatory considerations and risk flags"
    )
    semantic_mapping_rules: Dict[str, List[str]] = Field(
        default_factory=dict,
        description="Entity name variations"
    )
    builder_enrichment_rules: Dict[str, Dict[str, str]] = Field(
        default_factory=dict,
        description="Rules for enriching builder input"
    )
    intent_transformation_guidelines: Dict[str, Any] = Field(
        default_factory=dict,
        description="How to transform user intent"
    )
    safety_guardrails: Dict[str, Any] = Field(
        default_factory=dict,
        description="Safety constraints"
    )
    
    is_active: bool = Field(default=True, description="Whether this expert is active")


# ============ Mapped Blueprint (After Schema Mapping) ============


class SchemaMapping(BaseModel):
    """
    Mapping from business concept to actual schema
    """
    concept_name: str = Field(..., description="Business concept name")
    table: str = Field(..., description="Actual table name")
    column: str = Field(..., description="Actual column name")
    confidence: float = Field(..., description="Mapping confidence (0-1)")
    transformation: Optional[str] = Field(None, description="Any transformation needed")


class MappedBlueprint(BaseModel):
    """
    Blueprint after schema mapping
    Ready for SQL generation
    """
    blueprint: Blueprint = Field(..., description="Original blueprint")
    schema_mappings: List[SchemaMapping] = Field(..., description="Schema mappings")
    mapping_confidence: float = Field(..., description="Overall mapping confidence")
    warnings: List[str] = Field(default_factory=list, description="Mapping warnings")
    
    class Config:
        arbitrary_types_allowed = True
