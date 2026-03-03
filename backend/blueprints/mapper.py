"""
Schema Mapper - Late Binding Layer

Maps business concepts from blueprints to actual database schemas.
This is where the "magic" happens - translating semantic business terms
to actual table/column names.

Example:
- "revenue" → "total_amount" or "sales_value" or "revenue_usd"
- "customer_segment" → "customer_type" or "segment_id" or "classification"
"""

from typing import Dict, Any, List, Optional, Tuple
from backend.blueprints.models import (
    Blueprint,
    MappedBlueprint,
    SchemaMapping,
    Metric,
    Dimension
)
import logging
import json
from difflib import SequenceMatcher

logger = logging.getLogger(__name__)


class SchemaMapper:
    """
    Maps business concepts to actual database schema
    
    Uses multiple strategies:
    1. Exact name match
    2. Semantic similarity
    3. Type-based matching
    4. LLM-assisted matching (optional)
    """
    
    def __init__(self, use_llm: bool = True):
        self.use_llm = use_llm
        
        # Common semantic mappings (can be extended)
        self.semantic_mappings = {
            # Revenue/Sales
            "revenue": ["revenue", "sales", "total_amount", "sales_value", "amount", "total_sales"],
            "sales": ["sales", "revenue", "total_amount", "sales_value"],
            "amount": ["amount", "total", "value", "total_amount", "sum"],
            
            # Customer
            "customer": ["customer", "client", "account", "buyer"],
            "customer_segment": ["segment", "customer_type", "classification", "category"],
            "customer_id": ["customer_id", "client_id", "account_id", "cust_id"],
            
            # Time
            "date": ["date", "created_at", "timestamp", "created_date", "order_date"],
            "time_period": ["period", "date", "month", "year", "quarter"],
            
            # Product
            "product": ["product", "item", "sku", "article"],
            "product_category": ["category", "product_type", "classification"],
            
            # Invoice/Transaction
            "invoice": ["invoice", "transaction", "bill", "receipt"],
            "invoice_amount": ["amount", "total", "invoice_total", "total_amount"],
            "invoice_date": ["date", "invoice_date", "created_at", "timestamp"],
            
            # Vendor/Supplier
            "vendor": ["vendor", "supplier", "provider"],
            
            # Status
            "status": ["status", "state", "condition"],
            
            # Count/Quantity
            "count": ["count", "quantity", "number", "qty"],
            "quantity": ["quantity", "qty", "amount", "count"]
        }
    
    async def map_blueprint_to_schema(
        self,
        blueprint: Blueprint,
        workspace_schema: Dict[str, Any]
    ) -> MappedBlueprint:
        """
        Main mapping function
        
        Args:
            blueprint: The business intelligence blueprint
            workspace_schema: The actual database schema
            
        Returns:
            MappedBlueprint with schema mappings
        """
        logger.info(f"Mapping blueprint to schema for {blueprint.blueprint_type}")
        
        mappings: List[SchemaMapping] = []
        warnings: List[str] = []
        
        # Map metrics
        for metric in blueprint.intelligence_structure.metrics:
            mapping = await self._map_metric(metric, workspace_schema)
            if mapping:
                mappings.append(mapping)
            else:
                warnings.append(f"Could not map metric: {metric.name}")
        
        # Map dimensions
        for dimension in blueprint.intelligence_structure.dimensions:
            mapping = await self._map_dimension(dimension, workspace_schema)
            if mapping:
                mappings.append(mapping)
            else:
                warnings.append(f"Could not map dimension: {dimension.name}")
        
        # Calculate overall confidence
        if mappings:
            overall_confidence = sum(m.confidence for m in mappings) / len(mappings)
        else:
            overall_confidence = 0.0
        
        logger.info(f"Mapped {len(mappings)} concepts with confidence {overall_confidence:.2f}")
        
        return MappedBlueprint(
            blueprint=blueprint,
            schema_mappings=mappings,
            mapping_confidence=overall_confidence,
            warnings=warnings
        )
    
    async def _map_metric(
        self,
        metric: Metric,
        workspace_schema: Dict[str, Any]
    ) -> Optional[SchemaMapping]:
        """
        Map a business metric to actual schema
        """
        # Try multiple strategies
        strategies = [
            self._exact_match,
            self._semantic_match,
            self._type_based_match,
            self._fuzzy_match
        ]
        
        best_match = None
        best_confidence = 0.0
        
        for strategy in strategies:
            match = strategy(metric.name, workspace_schema, metric.type.value)
            if match and match[2] > best_confidence:
                best_match = match
                best_confidence = match[2]
        
        if best_match:
            table, column, confidence = best_match
            return SchemaMapping(
                concept_name=metric.name,
                table=table,
                column=column,
                confidence=confidence,
                transformation=self._get_transformation(metric)
            )
        
        return None
    
    async def _map_dimension(
        self,
        dimension: Dimension,
        workspace_schema: Dict[str, Any]
    ) -> Optional[SchemaMapping]:
        """
        Map a business dimension to actual schema
        """
        # Similar to metric mapping
        strategies = [
            self._exact_match,
            self._semantic_match,
            self._type_based_match,
            self._fuzzy_match
        ]
        
        best_match = None
        best_confidence = 0.0
        
        for strategy in strategies:
            match = strategy(dimension.name, workspace_schema, dimension.type.value)
            if match and match[2] > best_confidence:
                best_match = match
                best_confidence = match[2]
        
        if best_match:
            table, column, confidence = best_match
            return SchemaMapping(
                concept_name=dimension.name,
                table=table,
                column=column,
                confidence=confidence
            )
        
        return None
    
    def _exact_match(
        self,
        concept: str,
        schema: Dict[str, Any],
        type_hint: Optional[str] = None
    ) -> Optional[Tuple[str, str, float]]:
        """
        Strategy 1: Exact name match
        """
        views = schema.get("views", [])
        
        for view in views:
            view_name = view.get("view_name") or view.get("table_name")  # Support both naming conventions
            columns = view.get("columns", [])
            
            for column in columns:
                column_name = column.get("column_name")
                
                if column_name.lower() == concept.lower():
                    return (view_name, column_name, 1.0)
        
        return None
    
    def _semantic_match(
        self,
        concept: str,
        schema: Dict[str, Any],
        type_hint: Optional[str] = None
    ) -> Optional[Tuple[str, str, float]]:
        """
        Strategy 2: Semantic similarity using predefined mappings
        """
        # Get possible column names for this concept
        possible_names = self.semantic_mappings.get(concept.lower(), [])
        
        if not possible_names:
            return None
        
        views = schema.get("views", [])
        
        for view in views:
            view_name = view.get("view_name") or view.get("table_name")  # Support both naming conventions
            columns = view.get("columns", [])
            
            for column in columns:
                column_name = column.get("column_name")
                
                if column_name.lower() in possible_names:
                    # Calculate confidence based on position in list
                    confidence = 0.9 - (possible_names.index(column_name.lower()) * 0.1)
                    return (view_name, column_name, max(confidence, 0.5))
        
        return None
    
    def _type_based_match(
        self,
        concept: str,
        schema: Dict[str, Any],
        type_hint: Optional[str] = None
    ) -> Optional[Tuple[str, str, float]]:
        """
        Strategy 3: Match based on data type
        """
        if not type_hint:
            return None
        
        # Map business types to SQL types
        type_mappings = {
            "monetary": ["numeric", "decimal", "float", "money"],
            "percentage": ["numeric", "decimal", "float"],
            "count": ["integer", "bigint", "int"],
            "temporal": ["date", "timestamp", "datetime"],
            "categorical": ["varchar", "text", "char"]
        }
        
        expected_types = type_mappings.get(type_hint, [])
        if not expected_types:
            return None
        
        views = schema.get("views", [])
        
        for view in views:
            view_name = view.get("view_name") or view.get("table_name")  # Support both naming conventions
            columns = view.get("columns", [])
            
            for column in columns:
                column_name = column.get("column_name")
                column_type = column.get("column_type", "").lower()
                
                # Check if column name is similar to concept
                if self._similarity(concept, column_name) > 0.6:
                    # Check if type matches
                    if any(t in column_type for t in expected_types):
                        return (view_name, column_name, 0.7)
        
        return None
    
    def _fuzzy_match(
        self,
        concept: str,
        schema: Dict[str, Any],
        type_hint: Optional[str] = None
    ) -> Optional[Tuple[str, str, float]]:
        """
        Strategy 4: Fuzzy string matching
        """
        views = schema.get("views", [])
        
        best_match = None
        best_similarity = 0.0
        
        for view in views:
            view_name = view.get("view_name") or view.get("table_name")  # Support both naming conventions
            columns = view.get("columns", [])
            
            for column in columns:
                column_name = column.get("column_name")
                
                similarity = self._similarity(concept, column_name)
                
                if similarity > best_similarity and similarity > 0.7:
                    best_similarity = similarity
                    best_match = (view_name, column_name, similarity * 0.8)
        
        return best_match
    
    def _similarity(self, a: str, b: str) -> float:
        """
        Calculate string similarity (0-1)
        """
        return SequenceMatcher(None, a.lower(), b.lower()).ratio()
    
    def _get_transformation(self, metric: Metric) -> Optional[str]:
        """
        Get SQL transformation for derived metrics
        """
        if metric.comparison:
            if metric.comparison.value == "month_over_month":
                return "LAG_MOM"
            elif metric.comparison.value == "year_over_year":
                return "LAG_YOY"
        
        if metric.type.value == "percentage_change":
            return "PERCENT_CHANGE"
        
        return None
    
    def get_mapping_summary(self, mapped_blueprint: MappedBlueprint) -> Dict[str, Any]:
        """
        Get a human-readable summary of the mapping
        """
        return {
            "total_concepts": len(mapped_blueprint.schema_mappings),
            "average_confidence": mapped_blueprint.mapping_confidence,
            "warnings": mapped_blueprint.warnings,
            "mappings": [
                {
                    "concept": m.concept_name,
                    "table": m.table,
                    "column": m.column,
                    "confidence": f"{m.confidence:.2%}"
                }
                for m in mapped_blueprint.schema_mappings
            ]
        }


# Singleton instance
_mapper_instance = None


def get_schema_mapper() -> SchemaMapper:
    """
    Get the global schema mapper instance
    """
    global _mapper_instance
    if _mapper_instance is None:
        _mapper_instance = SchemaMapper()
    return _mapper_instance
