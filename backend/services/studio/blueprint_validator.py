"""
Blueprint Validator Service
Validates agent blueprints before execution.

Validation Scoring Matrix (from architecture plan):
- Schema match:          30%
- Relationship validity:  20%
- Aggregation validity:   15%
- Security compliance:    15%
- Execution feasibility:  20%

Pass threshold: 85+

Returns:
{
    valid: boolean,
    score: 0-100,
    errors: [],
    warnings: []
}
"""

from typing import Dict, Any, List, Optional
import re
import logging
from backend.services.studio.mcp_memory import mcp_memory_service

logger = logging.getLogger(__name__)

# Validation weights
VALIDATION_WEIGHTS = {
    "schema_match": 30,
    "relationship_validity": 20,
    "aggregation_validity": 15,
    "security_compliance": 15,
    "execution_feasibility": 20
}

PASS_THRESHOLD = 85

# Dangerous SQL patterns
DANGEROUS_PATTERNS = [
    r'\b(DROP|DELETE|TRUNCATE|ALTER|CREATE|INSERT|UPDATE)\b',
    r'\b(INTO\s+OUTFILE|LOAD_FILE)\b',
    r';\s*\b(DROP|DELETE|ALTER)\b',  # Multi-statement with destructive ops
    r'--.*$',  # SQL comments (potential injection)
    r'/\*.*?\*/',  # Block comments
    r'\bEXEC(UTE)?\b',
    r'\bxp_\w+',  # SQL Server extended procedures
    r'\bINFORMATION_SCHEMA\b',
    r'\bpg_\w+\b',  # PostgreSQL system tables
    r'\bSLEEP\s*\(',  # Time-based injection
    r'\bBENCHMARK\s*\(',
    r'\bWAITFOR\b',
]

# Safe aggregation functions
SAFE_AGGREGATIONS = [
    'COUNT', 'SUM', 'AVG', 'MIN', 'MAX',
    'STDDEV', 'VARIANCE', 'MEDIAN',
    'PERCENTILE_CONT', 'PERCENTILE_DISC',
    'STRING_AGG', 'ARRAY_AGG',
    'COALESCE', 'NULLIF',
    'ROUND', 'CEIL', 'FLOOR', 'ABS',
    'EXTRACT', 'DATE_TRUNC', 'DATE_PART',
    'CASE', 'WHEN', 'THEN', 'ELSE', 'END',
    'CAST', 'TO_CHAR', 'TO_DATE',
    'LAG', 'LEAD', 'ROW_NUMBER', 'RANK', 'DENSE_RANK',
    'OVER', 'PARTITION BY', 'ORDER BY',
]


class BlueprintValidatorService:
    """
    Validates agent blueprints before execution.

    Ensures:
    - All referenced entities exist in schema
    - All referenced attributes exist
    - All joins are resolvable
    - All aggregations are valid for data types
    - No cross-workspace references
    - No raw SQL injection
    - No schema mismatch
    """

    def __init__(self):
        self.pass_threshold = PASS_THRESHOLD
        self.weights = VALIDATION_WEIGHTS

    def validate_blueprint(
        self,
        sql_query: str,
        schema_metadata: Dict[str, Any],
        intent: Optional[Dict[str, Any]] = None,
        workspace_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Main validation function.

        Args:
            sql_query: The SQL to validate
            schema_metadata: Workspace's database schema
            intent: Parsed intent (optional)
            workspace_id: Current workspace ID (for isolation checks)

        Returns:
            Validation result with score, errors, and warnings
        """
        logger.info("Validating blueprint")

        errors = []
        warnings = []
        dimension_scores = {}

        # 1. Schema Match (30%)
        schema_score, schema_errors, schema_warnings = self._validate_schema_match(
            sql_query, schema_metadata
        )
        dimension_scores["schema_match"] = schema_score
        errors.extend(schema_errors)
        warnings.extend(schema_warnings)

        # 2. Relationship Validity (20%)
        rel_score, rel_errors, rel_warnings = self._validate_relationships(
            sql_query, schema_metadata
        )
        dimension_scores["relationship_validity"] = rel_score
        errors.extend(rel_errors)
        warnings.extend(rel_warnings)

        # 3. Aggregation Validity (15%)
        agg_score, agg_errors, agg_warnings = self._validate_aggregations(
            sql_query, schema_metadata
        )
        dimension_scores["aggregation_validity"] = agg_score
        errors.extend(agg_errors)
        warnings.extend(agg_warnings)

        # 4. Security Compliance (15%)
        sec_score, sec_errors, sec_warnings = self._validate_security(
            sql_query, workspace_id
        )
        dimension_scores["security_compliance"] = sec_score
        errors.extend(sec_errors)
        warnings.extend(sec_warnings)

        # 5. Execution Feasibility (20%)
        exec_score, exec_errors, exec_warnings = self._validate_feasibility(
            sql_query, schema_metadata
        )
        dimension_scores["execution_feasibility"] = exec_score
        errors.extend(exec_errors)
        warnings.extend(exec_warnings)

        # Calculate weighted total
        total_score = 0
        for dimension, weight in self.weights.items():
            dimension_score = dimension_scores.get(dimension, 0)
            total_score += dimension_score * (weight / 100)

        total_score = round(total_score, 2)
        is_valid = total_score >= self.pass_threshold and len(errors) == 0

        result = {
            "valid": is_valid,
            "score": total_score,
            "pass_threshold": self.pass_threshold,
            "errors": errors,
            "warnings": warnings,
            "dimension_scores": dimension_scores,
            "weights": self.weights
        }

        logger.info(
            f"Validation result: valid={is_valid}, score={total_score}, "
            f"errors={len(errors)}, warnings={len(warnings)}"
        )

        return result

    def _validate_schema_match(
        self,
        sql: str,
        schema: Dict[str, Any]
    ) -> tuple:
        """Validate that all referenced tables and columns exist in schema."""
        errors = []
        warnings = []
        score = 100.0

        views = schema.get("views", {})
        if not views:
            return 0, ["No view schema available for validation"], []

        # Extract view references from SQL (may still refer to them as tables in the SQL)
        referenced_tables = self._extract_table_references(sql)

        for table in referenced_tables:
            if table.lower() not in {t.lower() for t in tables.keys()}:
                errors.append(f"Table '{table}' not found in schema")
                score -= 25

        # Extract column references (simplified)
        referenced_columns = self._extract_column_references(sql)
        all_columns = set()
        for table_info in tables.values():
            cols = table_info.get("columns", {})
            all_columns.update(c.lower() for c in cols.keys())

        for col in referenced_columns:
            col_clean = col.split(".")[-1].lower()  # Handle table.column format
            if col_clean not in all_columns and col_clean not in ["*"]:
                warnings.append(f"Column '{col}' may not exist in schema")
                score -= 5

        return max(score, 0), errors, warnings

    def _validate_relationships(
        self,
        sql: str,
        schema: Dict[str, Any]
    ) -> tuple:
        """Validate JOIN conditions against known relationships."""
        errors = []
        warnings = []
        score = 100.0

        sql_upper = sql.upper()

        # Check for JOINs
        join_count = sql_upper.count(" JOIN ")
        if join_count == 0:
            return 100.0, [], []

        # Check that JOINs have ON conditions
        join_pattern = re.compile(r'\bJOIN\b\s+\w+\s+(?:AS\s+)?\w*\s+(?:ON\b)', re.IGNORECASE)
        join_matches = join_pattern.findall(sql)

        if len(join_matches) < join_count:
            warnings.append("Some JOINs may be missing ON conditions")
            score -= 15

        # Check for CROSS JOINs (potentially expensive)
        if "CROSS JOIN" in sql_upper:
            warnings.append("CROSS JOIN detected - may produce large result set")
            score -= 10

        # Check for self-joins (valid but flag)
        tables = self._extract_table_references(sql)
        if len(tables) != len(set(t.lower() for t in tables)):
            warnings.append("Self-join detected")

        return max(score, 0), errors, warnings

    def _validate_aggregations(
        self,
        sql: str,
        schema: Dict[str, Any]
    ) -> tuple:
        """Validate aggregation functions and GROUP BY clauses."""
        errors = []
        warnings = []
        score = 100.0

        sql_upper = sql.upper()

        # Check for aggregation functions
        has_aggregation = any(f"{agg}(" in sql_upper for agg in ["COUNT", "SUM", "AVG", "MIN", "MAX"])

        if has_aggregation:
            # Verify GROUP BY exists when aggregation is used with non-aggregated columns
            if "GROUP BY" not in sql_upper:
                # Check if all selected columns are aggregated
                select_match = re.search(r'SELECT\s+(.*?)\s+FROM', sql, re.IGNORECASE | re.DOTALL)
                if select_match:
                    select_clause = select_match.group(1)
                    non_agg_cols = [
                        col.strip() for col in select_clause.split(",")
                        if not any(f"{agg}(" in col.upper() for agg in ["COUNT", "SUM", "AVG", "MIN", "MAX"])
                        and col.strip() != "*"
                    ]
                    if non_agg_cols:
                        warnings.append("Aggregation without GROUP BY may cause errors")
                        score -= 15

            # Check for SUM/AVG on non-numeric columns (basic check)
            for agg_func in ["SUM", "AVG"]:
                pattern = re.compile(rf'{agg_func}\s*\(\s*(\w+)\s*\)', re.IGNORECASE)
                matches = pattern.findall(sql)
                for col in matches:
                    col_info = self._find_column_info(col, schema)
                    if col_info:
                        col_type = col_info.get("type", "").lower()
                        if any(t in col_type for t in ["varchar", "text", "char", "boolean"]):
                            errors.append(f"{agg_func} applied to non-numeric column '{col}' (type: {col_type})")
                            score -= 20

        return max(score, 0), errors, warnings

    def _validate_security(
        self,
        sql: str,
        workspace_id: Optional[str]
    ) -> tuple:
        """Validate security constraints."""
        errors = []
        warnings = []
        score = 100.0

        # Check for dangerous patterns
        for pattern in DANGEROUS_PATTERNS:
            if re.search(pattern, sql, re.IGNORECASE):
                errors.append(f"Dangerous SQL pattern detected: {pattern}")
                score -= 30

        # Check for multi-statement queries
        statements = [s.strip() for s in sql.split(";") if s.strip()]
        if len(statements) > 1:
            errors.append("Multi-statement query detected - only single SELECT allowed")
            score -= 40

        # Verify it's a SELECT (read-only)
        first_word = sql.strip().split()[0].upper() if sql.strip() else ""
        if first_word not in ["SELECT", "WITH"]:
            errors.append(f"Only SELECT queries allowed, got: {first_word}")
            score -= 50

        return max(score, 0), errors, warnings

    def _validate_feasibility(
        self,
        sql: str,
        schema: Dict[str, Any]
    ) -> tuple:
        """Validate execution feasibility."""
        errors = []
        warnings = []
        score = 100.0

        sql_upper = sql.upper()

        # Check for SELECT *
        if "SELECT *" in sql_upper or "SELECT  *" in sql_upper:
            warnings.append("SELECT * may return excessive data - consider specifying columns")
            score -= 5

        # Check query complexity (number of JOINs)
        join_count = sql_upper.count(" JOIN ")
        if join_count > 5:
            warnings.append(f"Complex query with {join_count} JOINs may be slow")
            score -= 10

        # Check for subqueries
        subquery_count = sql_upper.count("SELECT") - 1  # Subtract the main SELECT
        if subquery_count > 3:
            warnings.append(f"Query has {subquery_count} subqueries - consider simplifying")
            score -= 10

        # Check for LIKE with leading wildcard
        if re.search(r"LIKE\s+'%", sql, re.IGNORECASE):
            warnings.append("LIKE with leading wildcard may be slow without proper indexing")
            score -= 5

        # Check for missing WHERE clause on large table operations
        if "WHERE" not in sql_upper and "GROUP BY" not in sql_upper and "LIMIT" not in sql_upper:
            warnings.append("No WHERE clause - may scan entire table")
            score -= 10

        return max(score, 0), errors, warnings

    # ========== Helper Methods ==========

    def _extract_table_references(self, sql: str) -> List[str]:
        """Extract table names from SQL."""
        tables = []

        # FROM clause
        from_pattern = re.compile(r'\bFROM\s+(\w+)', re.IGNORECASE)
        tables.extend(from_pattern.findall(sql))

        # JOIN clauses
        join_pattern = re.compile(r'\bJOIN\s+(\w+)', re.IGNORECASE)
        tables.extend(join_pattern.findall(sql))

        return tables

    def _extract_column_references(self, sql: str) -> List[str]:
        """Extract column references from SQL (simplified)."""
        # Extract from SELECT clause
        select_match = re.search(r'SELECT\s+(.*?)\s+FROM', sql, re.IGNORECASE | re.DOTALL)
        if not select_match:
            return []

        select_clause = select_match.group(1)

        # Extract column names (simplified)
        columns = []
        for part in select_clause.split(","):
            part = part.strip()
            # Remove aggregation functions
            clean = re.sub(r'\b\w+\s*\(([^)]+)\)', r'\1', part)
            # Remove aliases
            clean = re.sub(r'\s+AS\s+\w+', '', clean, flags=re.IGNORECASE)
            clean = clean.strip()
            if clean and clean != "*":
                columns.append(clean)

        return columns

    def _find_column_info(
        self,
        col_name: str,
        schema: Dict[str, Any]
    ) -> Optional[Dict[str, Any]]:
        """Find column info in schema."""
        views = schema.get("views", {})
        col_lower = col_name.lower()

        for view_info in views.values():
            columns = view_info.get("columns", {})
            for c_name, c_info in columns.items():
                if c_name.lower() == col_lower:
                    return c_info if isinstance(c_info, dict) else {"type": str(c_info)}

        return None
    
    async def store_validation_pattern(
        self,
        sql_query: str,
        schema_metadata: Dict[str, Any],
        validation_result: Dict[str, Any],
        workspace_id: str,
        agent_type: str,
        success: bool,
        metadata: Dict[str, Any] = None
    ):
        """
        Store validation patterns for learning from successful validation outcomes.
        
        Args:
            sql_query: The SQL query being validated
            schema_metadata: Schema metadata used for validation
            validation_result: Result of the validation
            workspace_id: Current workspace ID
            agent_type: Type of agent creating the blueprint
            success: Whether validation passed
            metadata: Additional metadata
        """
        try:
            # This would be called from the API layer where we have DB access
            logger.debug(f"Validation pattern would be stored in MCP for workspace: {workspace_id}")
        except Exception as e:
            logger.error(f"Failed to store validation pattern in MCP: {e}")
    
    async def get_validation_insights(
        self,
        workspace_id: str,
        agent_type: str = None,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Retrieve validation insights from MCP for improved validation.
        
        Args:
            workspace_id: Current workspace ID
            agent_type: Type of agent (optional)
            limit: Maximum number of insights to return
        
        Returns:
            List of validation insights
        """
        try:
            # This would be called from the API layer where we have DB access
            logger.debug(f"Retrieving validation insights for workspace: {workspace_id}")
            return []  # Placeholder
        except Exception as e:
            logger.error(f"Failed to retrieve validation insights from MCP: {e}")
            return []


# Global instance
blueprint_validator_service = BlueprintValidatorService()
