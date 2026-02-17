"""
Query Generation Engine - SQL Generation from Blueprints

Converts mapped blueprints into optimized SQL queries.
This is the final step: Blueprint + Schema Mapping → SQL

The engine knows HOW to write SQL, but the blueprint knows WHAT to analyze.
"""

from typing import Dict, Any, List, Optional
from backend.blueprints.models import (
    MappedBlueprint,
    ReportBlueprint,
    AnalysisBlueprint,
    SchemaMapping,
    Metric,
    Dimension,
    ComparisonType,
    AggregationType,
    DetectionMethod
)
import logging

logger = logging.getLogger(__name__)


class QueryGenerationEngine:
    """
    Generates SQL from mapped blueprints
    
    Supports:
    - PostgreSQL (primary)
    - MySQL (secondary)
    - Dialect-specific optimizations
    """
    
    def __init__(self, db_type: str = "postgresql"):
        self.db_type = db_type.lower()
    
    async def generate_sql(
        self,
        mapped_blueprint: MappedBlueprint
    ) -> str:
        """
        Main SQL generation function
        
        Args:
            mapped_blueprint: Blueprint with schema mappings
            
        Returns:
            Optimized SQL query
        """
        blueprint = mapped_blueprint.blueprint
        
        if isinstance(blueprint, ReportBlueprint):
            return await self._generate_report_sql(mapped_blueprint)
        elif isinstance(blueprint, AnalysisBlueprint):
            return await self._generate_analysis_sql(mapped_blueprint)
        else:
            raise ValueError(f"Unknown blueprint type: {type(blueprint)}")
    
    async def _generate_report_sql(
        self,
        mapped_blueprint: MappedBlueprint
    ) -> str:
        """
        Generate SQL for report blueprints
        
        Example: Revenue growth by customer segment
        """
        blueprint: ReportBlueprint = mapped_blueprint.blueprint
        mappings = {m.concept_name: m for m in mapped_blueprint.schema_mappings}
        
        # Build SELECT clause
        select_parts = []
        group_by_parts = []
        
        # Add dimensions
        for dimension in blueprint.intelligence_structure.dimensions:
            if dimension.name in mappings:
                mapping = mappings[dimension.name]
                
                if dimension.type.value == "temporal":
                    # Handle time dimensions with granularity
                    granularity = dimension.granularity or "month"
                    time_expr = self._get_time_expression(
                        mapping.column,
                        granularity
                    )
                    select_parts.append(f"{time_expr} as {dimension.name}")
                    group_by_parts.append(time_expr)
                else:
                    select_parts.append(f"{mapping.table}.{mapping.column} as {dimension.name}")
                    group_by_parts.append(f"{mapping.table}.{mapping.column}")
        
        # Add metrics
        for metric in blueprint.intelligence_structure.metrics:
            if metric.name in mappings:
                mapping = mappings[metric.name]
                metric_expr = self._get_metric_expression(metric, mapping)
                select_parts.append(f"{metric_expr} as {metric.name}")
        
        # Build FROM clause
        # Determine primary table (table with most mappings)
        table_counts = {}
        for mapping in mapped_blueprint.schema_mappings:
            table_counts[mapping.table] = table_counts.get(mapping.table, 0) + 1
        
        primary_table = max(table_counts, key=table_counts.get)
        from_clause = f"FROM {primary_table}"
        
        # Build WHERE clause
        where_parts = []
        for filter_item in blueprint.intelligence_structure.filters:
            if filter_item.dimension in mappings:
                mapping = mappings[filter_item.dimension]
                where_expr = self._get_filter_expression(filter_item, mapping)
                if where_expr:
                    where_parts.append(where_expr)
        
        where_clause = f"WHERE {' AND '.join(where_parts)}" if where_parts else ""
        
        # Build GROUP BY clause
        group_by_clause = f"GROUP BY {', '.join(group_by_parts)}" if group_by_parts else ""
        
        # Build ORDER BY clause
        order_by_parts = []
        if blueprint.intelligence_structure.segmentation:
            seg = blueprint.intelligence_structure.segmentation
            if seg.time_dimension and seg.time_dimension in mappings:
                order_by_parts.append(seg.time_dimension)
            if seg.primary and seg.primary in mappings:
                order_by_parts.append(seg.primary)
        
        order_by_clause = f"ORDER BY {', '.join(order_by_parts)}" if order_by_parts else ""
        
        # Assemble query
        sql_parts = [
            f"SELECT {', '.join(select_parts)}",
            from_clause,
            where_clause,
            group_by_clause,
            order_by_clause
        ]
        
        sql = "\n".join(part for part in sql_parts if part)
        
        logger.debug(f"Generated report SQL:\n{sql}")
        return sql
    
    async def _generate_analysis_sql(
        self,
        mapped_blueprint: MappedBlueprint
    ) -> str:
        """
        Generate SQL for analysis blueprints
        
        Example: Anomaly detection on invoice amounts
        """
        blueprint: AnalysisBlueprint = mapped_blueprint.blueprint
        mappings = {m.concept_name: m for m in mapped_blueprint.schema_mappings}
        
        detection_method = blueprint.detection_strategy.method
        
        if detection_method == DetectionMethod.Z_SCORE:
            return await self._generate_zscore_sql(blueprint, mappings)
        elif detection_method == DetectionMethod.THRESHOLD:
            return await self._generate_threshold_sql(blueprint, mappings)
        elif detection_method == DetectionMethod.MOVING_AVERAGE:
            return await self._generate_moving_average_sql(blueprint, mappings)
        else:
            # Fallback to basic query
            return await self._generate_basic_analysis_sql(blueprint, mappings)
    
    async def _generate_zscore_sql(
        self,
        blueprint: AnalysisBlueprint,
        mappings: Dict[str, SchemaMapping]
    ) -> str:
        """
        Generate Z-score anomaly detection SQL
        """
        # Get primary metric
        primary_metric = blueprint.intelligence_structure.metrics[0]
        metric_mapping = mappings[primary_metric.name]
        
        # Determine primary table
        primary_table = metric_mapping.table
        
        # Build CTE for statistics
        sql = f"""
WITH stats AS (
    SELECT 
        AVG({metric_mapping.column}) as mean_value,
        STDDEV({metric_mapping.column}) as std_dev
    FROM {primary_table}
    WHERE {metric_mapping.column} IS NOT NULL
),
scored_data AS (
    SELECT 
        *,
        ABS(({metric_mapping.column} - stats.mean_value) / NULLIF(stats.std_dev, 0)) as z_score
    FROM {primary_table}
    CROSS JOIN stats
    WHERE {metric_mapping.column} IS NOT NULL
)
SELECT *
FROM scored_data
WHERE z_score > {blueprint.detection_strategy.confidence_threshold * 3}
ORDER BY z_score DESC
"""
        
        logger.debug(f"Generated Z-score SQL:\n{sql}")
        return sql.strip()
    
    async def _generate_threshold_sql(
        self,
        blueprint: AnalysisBlueprint,
        mappings: Dict[str, SchemaMapping]
    ) -> str:
        """
        Generate threshold-based detection SQL
        """
        primary_metric = blueprint.intelligence_structure.metrics[0]
        metric_mapping = mappings[primary_metric.name]
        primary_table = metric_mapping.table
        
        threshold = blueprint.detection_strategy.threshold
        
        if threshold.operator == "greater_than":
            condition = f"{metric_mapping.column} > {threshold.value}"
        elif threshold.operator == "less_than":
            condition = f"{metric_mapping.column} < {threshold.value}"
        elif threshold.operator == "equals":
            condition = f"{metric_mapping.column} = {threshold.value}"
        else:
            condition = "1=1"
        
        sql = f"""
SELECT *
FROM {primary_table}
WHERE {condition}
ORDER BY {metric_mapping.column} DESC
"""
        
        logger.debug(f"Generated threshold SQL:\n{sql}")
        return sql.strip()
    
    async def _generate_moving_average_sql(
        self,
        blueprint: AnalysisBlueprint,
        mappings: Dict[str, SchemaMapping]
    ) -> str:
        """
        Generate moving average detection SQL
        """
        primary_metric = blueprint.intelligence_structure.metrics[0]
        metric_mapping = mappings[primary_metric.name]
        primary_table = metric_mapping.table
        
        # Find time dimension
        time_dimension = None
        for dim in blueprint.intelligence_structure.dimensions:
            if dim.type.value == "temporal" and dim.name in mappings:
                time_dimension = mappings[dim.name]
                break
        
        if not time_dimension:
            # Fallback to basic query
            return await self._generate_basic_analysis_sql(blueprint, mappings)
        
        sql = f"""
WITH moving_avg AS (
    SELECT 
        *,
        AVG({metric_mapping.column}) OVER (
            ORDER BY {time_dimension.column}
            ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
        ) as ma_7,
        STDDEV({metric_mapping.column}) OVER (
            ORDER BY {time_dimension.column}
            ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
        ) as std_7
    FROM {primary_table}
)
SELECT *
FROM moving_avg
WHERE ABS({metric_mapping.column} - ma_7) > (2 * NULLIF(std_7, 0))
ORDER BY {time_dimension.column} DESC
"""
        
        logger.debug(f"Generated moving average SQL:\n{sql}")
        return sql.strip()
    
    async def _generate_basic_analysis_sql(
        self,
        blueprint: AnalysisBlueprint,
        mappings: Dict[str, SchemaMapping]
    ) -> str:
        """
        Generate basic analysis SQL (fallback)
        """
        # Similar to report SQL but simpler
        select_parts = []
        
        for metric in blueprint.intelligence_structure.metrics:
            if metric.name in mappings:
                mapping = mappings[metric.name]
                select_parts.append(f"{mapping.table}.{mapping.column} as {metric.name}")
        
        for dimension in blueprint.intelligence_structure.dimensions:
            if dimension.name in mappings:
                mapping = mappings[dimension.name]
                select_parts.append(f"{mapping.table}.{mapping.column} as {dimension.name}")
        
        # Determine primary table
        primary_table = list(mappings.values())[0].table
        
        sql = f"""
SELECT {', '.join(select_parts)}
FROM {primary_table}
"""
        
        return sql.strip()
    
    def _get_time_expression(self, column: str, granularity: str) -> str:
        """
        Get time truncation expression based on database type
        """
        if self.db_type == "postgresql":
            return f"DATE_TRUNC('{granularity}', {column})"
        elif self.db_type == "mysql":
            if granularity == "month":
                return f"DATE_FORMAT({column}, '%Y-%m-01')"
            elif granularity == "year":
                return f"DATE_FORMAT({column}, '%Y-01-01')"
            else:
                return f"DATE({column})"
        else:
            return column
    
    def _get_metric_expression(
        self,
        metric: Metric,
        mapping: SchemaMapping
    ) -> str:
        """
        Get metric calculation expression
        """
        column = f"{mapping.table}.{mapping.column}"
        
        if metric.aggregation:
            agg = metric.aggregation.value.upper()
            if agg == "AVERAGE":
                agg = "AVG"
            elif agg == "STANDARD_DEVIATION":
                agg = "STDDEV"
            
            expr = f"{agg}({column})"
        else:
            expr = column
        
        # Handle transformations
        if mapping.transformation == "PERCENT_CHANGE":
            # This would be handled in a CTE or window function
            pass
        
        return expr
    
    def _get_filter_expression(
        self,
        filter_item,
        mapping: SchemaMapping
    ) -> Optional[str]:
        """
        Get filter WHERE expression
        """
        column = f"{mapping.table}.{mapping.column}"
        operator = filter_item.operator
        value = filter_item.value
        
        if operator == "equals":
            return f"{column} = '{value}'"
        elif operator == "not_equals":
            return f"{column} != '{value}'"
        elif operator == "greater_than":
            return f"{column} > {value}"
        elif operator == "less_than":
            return f"{column} < {value}"
        elif operator == "in":
            values = "', '".join(str(v) for v in value)
            return f"{column} IN ('{values}')"
        elif operator == "last_n_periods":
            unit = filter_item.unit or "days"
            if self.db_type == "postgresql":
                return f"{column} >= CURRENT_DATE - INTERVAL '{value} {unit}'"
            elif self.db_type == "mysql":
                return f"{column} >= DATE_SUB(CURDATE(), INTERVAL {value} {unit.upper()})"
        
        return None


# Singleton instance
_engine_instance = None


def get_query_engine(db_type: str = "postgresql") -> QueryGenerationEngine:
    """
    Get the global query engine instance
    """
    global _engine_instance
    if _engine_instance is None or _engine_instance.db_type != db_type:
        _engine_instance = QueryGenerationEngine(db_type)
    return _engine_instance
