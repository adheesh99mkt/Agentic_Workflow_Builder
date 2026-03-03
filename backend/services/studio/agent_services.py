"""
Agent Builder Services — Shared 9-Service Module
-------------------------------------------------
All 9 agent services are implemented here as a single, shared module.
All 3 builders (Report, Analysis, Domain Expert) import from this module.

Services:
    1. SemanticWordPickerService   — extracts keywords and concepts from user prompts
    2. DBViewPickerService         — selects relevant database views from schema
    3. UserPromptEnhancerService   — enriches prompt with schema and join context
    4. QueryValidatorService       — validates SQL via MCP, LLM-repairs on failure
    5. ExecuteAgentQueryService    — executes SQL via icap-postgres-mcp, filters results
    6. TableRepresentationCreator  — creates formatted, business-friendly table data
    7. SummaryGeneratorService     — generates executive summary from query results
    8. InsightGeneratorService     — generates analytical insights and anomaly alerts
    9. VisualChartGeneratorService — selects chart types and builds Recharts config

Usage:
    from backend.services.studio.agent_services import (
        SemanticWordPickerService,
        DBViewPickerService,
        UserPromptEnhancerService,
        QueryValidatorService,
        ExecuteAgentQueryService,
        TableRepresentationCreator,
        SummaryGeneratorService,
        InsightGeneratorService,
        VisualChartGeneratorService,
        AgentServices,  # convenience wrapper with all 9 services
    )

    # Quick usage via shared instance:
    services = AgentServices()
    keywords = services.semantic_word_picker.extract_keywords("invoice report")
    views = services.db_view_picker.find_relevant_views(keywords, schema_metadata)
"""

import json
import logging
import os
import re
from typing import Any, Dict, List, Optional, Tuple

import httpx

from backend.config import settings
from backend.services.studio.agent_builder_mcp_client import agent_builder_mcp_client

logger = logging.getLogger(__name__)

# Load default prompts once at module level
_PROMPTS_FILE = os.path.normpath(
    os.path.join(
        os.path.dirname(__file__),
        "../../api/templates/default_agent_prompts.json",
    )
)
_DEFAULT_PROMPTS: Dict[str, Any] = {}
try:
    with open(_PROMPTS_FILE, encoding="utf-8") as _f:
        _DEFAULT_PROMPTS = json.load(_f)
    logger.info(f"AgentServices: loaded prompts from {_PROMPTS_FILE}")
except Exception as _e:
    logger.warning(f"AgentServices: could not load prompts: {_e}")


def _get_service_prompt(service_key: str, field: str = "prompt") -> str:
    """Get a prompt string from the default prompts JSON."""
    return _DEFAULT_PROMPTS.get("services", {}).get(service_key, {}).get(field, "")


# ─────────────────────────────────────────────────────────────────────────────
# 1. Semantic Word Picker
# ─────────────────────────────────────────────────────────────────────────────

class SemanticWordPickerService:
    """
    Service 1: Extract meaningful keywords, entities, and business concepts
    from the user's natural language request.

    Used by all 3 builders to determine which views to load and how to
    frame the SQL generation.
    """

    def extract_keywords(self, user_prompt: str) -> Dict[str, Any]:
        """
        Extract keywords and concepts from a user prompt without LLM.
        Returns structured keyword data for downstream services.

        Args:
            user_prompt: Raw user input string

        Returns:
            {
                keywords:      list of domain-specific terms
                entities:      primary business entity names
                metrics:       measurement/aggregation keywords
                filters:       filter/condition keywords
                time_period:   detected time reference or None
                intent_type:   report | analysis | comparison | monitoring | compliance
                priority_views: ordered list of view name hints
            }
        """
        prompt_lower = user_prompt.lower()
        words = re.split(r"\W+", prompt_lower)
        words = [w for w in words if len(w) > 2]

        # Entity detection
        entity_keywords = [
            "invoice", "document", "vendor", "payment", "order", "customer",
            "transaction", "product", "shipment", "contract", "approval",
            "budget", "expense", "receipt", "supplier", "account"
        ]
        entities = [e for e in entity_keywords if e in prompt_lower]

        # Metric detection
        metric_keywords = [
            "total", "sum", "count", "average", "avg", "max", "min",
            "amount", "value", "percentage", "rate", "ratio", "trend",
            "top", "bottom", "highest", "lowest", "most", "least"
        ]
        metrics = [m for m in metric_keywords if m in words]

        # Filter detection
        filter_keywords = [
            "pending", "approved", "rejected", "overdue", "active", "inactive",
            "completed", "failed", "cancelled", "draft", "processed"
        ]
        filters = [f for f in filter_keywords if f in words]

        # Time detection
        time_keywords = {
            "today": "today", "yesterday": "yesterday",
            "week": "last_7_days", "month": "last_30_days",
            "year": "last_365_days", "quarter": "last_quarter",
            "ytd": "year_to_date", "mtd": "month_to_date",
        }
        time_period = next(
            (v for k, v in time_keywords.items() if k in prompt_lower), None
        )

        # Intent type classification
        analysis_signals = ["trend", "pattern", "anomaly", "correlation", "outlier", "compare", "analysis"]
        compliance_signals = ["compliance", "violation", "rule", "policy", "audit", "breach"]
        monitoring_signals = ["monitor", "alert", "watch", "track", "flag", "notify"]
        comparison_signals = ["compare", "vs", "versus", "difference", "benchmark"]

        if any(w in words for w in compliance_signals):
            intent_type = "compliance"
        elif any(w in words for w in analysis_signals):
            intent_type = "analysis"
        elif any(w in words for w in monitoring_signals):
            intent_type = "monitoring"
        elif any(w in words for w in comparison_signals):
            intent_type = "comparison"
        else:
            intent_type = "report"

        # Priority view hints (entity → view name fragments)
        priority_views = [f"icap_{e}" for e in entities] + entities

        return {
            "keywords": list(set(words)),
            "entities": entities,
            "metrics": list(set(metrics)),
            "filters": list(set(filters)),
            "time_period": time_period,
            "intent_type": intent_type,
            "priority_views": priority_views,
            "original_prompt": user_prompt,
        }

    def get_prompt(self) -> str:
        """Return the service's default prompt from default_agent_prompts.json."""
        return _get_service_prompt("semantic_word_picker")


# ─────────────────────────────────────────────────────────────────────────────
# 2. DB View Picker
# ─────────────────────────────────────────────────────────────────────────────

class DBViewPickerService:
    """
    Service 2: Select the most relevant database views from workspace schema
    based on extracted semantic keywords.

    Uses a scoring algorithm to rank views by name and column relevance.
    All 3 builders use this to determine which views to pass to the SQL builder.
    """

    def find_relevant_views(
        self,
        keywords_result: Dict[str, Any],
        schema_metadata: Dict[str, Any],
        max_views: int = 10,
    ) -> Dict[str, Any]:
        """
        Find and rank relevant views from schema based on keywords.

        Args:
            keywords_result: Output from SemanticWordPickerService.extract_keywords()
            schema_metadata: Workspace schema dict with 'views' key
            max_views:       Maximum number of views to return

        Returns:
            {
                selected_views:  dict of {view_name: view_info} (scored + sorted)
                primary_view:    name of the highest-scoring view
                schemas:         same as selected_views
                confidence_scores: {view_name: score}
                join_paths:      {fk_col_name: target_view_name}
            }
        """
        views: Dict[str, Any] = schema_metadata.get("views", {})
        if not views:
            return {
                "selected_views": {},
                "primary_view": None,
                "schemas": {},
                "confidence_scores": {},
                "join_paths": {},
            }

        keywords = set(keywords_result.get("keywords", []))
        entities = set(keywords_result.get("entities", []))
        metrics = set(keywords_result.get("metrics", []))
        priority_hints = keywords_result.get("priority_views", [])

        scores: Dict[str, float] = {}

        for view_name, view_info in views.items():
            score = 0.0
            vn_lower = view_name.lower()

            # Priority hints (strong match)
            for hint in priority_hints:
                if hint.lower() in vn_lower:
                    score += 5.0

            # Entity match in view name
            for entity in entities:
                if entity in vn_lower:
                    score += 3.0

            # Keyword match in view name
            for kw in keywords:
                if len(kw) > 3 and kw in vn_lower:
                    score += 1.0

            # Column-level matching
            cols = view_info.get("columns", {})
            for col_name in cols:
                col_lower = col_name.lower()
                for kw in keywords:
                    if len(kw) > 3 and kw in col_lower:
                        score += 0.5
                for metric in metrics:
                    if metric in col_lower:
                        score += 0.3

            scores[view_name] = score

        # Sort by score descending
        sorted_views = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        top_views = sorted_views[:max_views]

        selected_views = {vn: views[vn] for vn, _ in top_views}
        primary_view = top_views[0][0] if top_views else None

        # Detect JOIN paths: UUID FK columns in primary view → related views
        join_paths: Dict[str, str] = {}
        if primary_view:
            primary_cols = views.get(primary_view, {}).get("columns", {})
            for col_name, col_info in primary_cols.items():
                col_type = col_info.get("type", "") if isinstance(col_info, dict) else str(col_info)
                col_type = col_type.lower().strip()
                if col_type == "uuid" and col_name.endswith("_id") and col_name != "id":
                    entity_root = re.sub(r"_id$", "", col_name.lower())
                    for vn in views:
                        if vn != primary_view and entity_root in vn.lower():
                            join_paths[col_name] = vn
                            break

        confidence_scores = {vn: score for vn, score in sorted_views}

        return {
            "selected_views": selected_views,
            "primary_view": primary_view,
            "schemas": selected_views,
            "confidence_scores": confidence_scores,
            "join_paths": join_paths,
        }

    def get_prompt(self) -> str:
        return _get_service_prompt("db_view_picker")


# ─────────────────────────────────────────────────────────────────────────────
# 3. User Prompt Enhancer
# ─────────────────────────────────────────────────────────────────────────────

class UserPromptEnhancerService:
    """
    Service 3: Enhance the user's original prompt with technical schema
    details, join paths, and SQL-generation guidance.

    All 3 builders use this to prepare a detailed technical prompt for
    SQL generation and for the agent's main_prompt metadata.
    """

    def enhance_prompt(
        self,
        original_prompt: str,
        view_picker_result: Dict[str, Any],
        keywords_result: Dict[str, Any],
        engine_type: str = "report",
    ) -> str:
        """
        Build an enhanced technical prompt from the view picker results.

        Args:
            original_prompt:    User's raw input
            view_picker_result: Output from DBViewPickerService.find_relevant_views()
            keywords_result:    Output from SemanticWordPickerService.extract_keywords()
            engine_type:        report | analysis | domain_expert

        Returns:
            Enhanced prompt string for SQL generation / agent main_prompt
        """
        selected_views = view_picker_result.get("selected_views", {})
        primary_view = view_picker_result.get("primary_view", "")
        join_paths = view_picker_result.get("join_paths", {})
        intent_type = keywords_result.get("intent_type", "report")
        metrics = keywords_result.get("metrics", [])
        filters = keywords_result.get("filters", [])
        time_period = keywords_result.get("time_period")

        lines = [
            f"OBJECTIVE: {original_prompt}",
            f"INTENT TYPE: {intent_type} | ENGINE: {engine_type}",
            "",
            f"PRIMARY VIEW: {primary_view}",
        ]

        # Join paths
        if join_paths:
            lines.append("JOIN PATHS (UUID FK → related view):")
            for fk_col, target_view in join_paths.items():
                lines.append(f"  {primary_view}.{fk_col} → {target_view}.id")
        lines.append("")

        # Available views summary
        lines.append("AVAILABLE VIEWS (use only these, never raw tables):")
        for vn, vinfo in list(selected_views.items())[:5]:
            cols = vinfo.get("columns", {})
            col_list = ", ".join(list(cols.keys())[:10])
            lines.append(f"  • {vn}: [{col_list}]")
        lines.append("")

        # Required output criteria
        lines.append("SQL REQUIREMENTS:")
        lines.append("  1. Use only views listed above — no raw tables")
        lines.append("  2. Use explicit column list — no SELECT *")
        lines.append("  3. Exclude UUID, JSONB, bytea columns from output")
        lines.append("  4. Exclude internal columns: id, *_id, tenant_*, workspace_*")
        lines.append("  5. Format timestamps: TO_CHAR(col, 'DD-Mon-YYYY HH24:MI')")
        lines.append("  6. Format dates: TO_CHAR(col, 'DD-Mon-YYYY')")
        lines.append("  7. Always add LIMIT 10")
        if join_paths:
            lines.append("  8. Use LEFT JOINs for all FK→PK relationships listed above")
        if metrics:
            lines.append(f"  9. Include these metrics: {', '.join(metrics[:5])}")
        if filters:
            lines.append(f"  10. Apply these filters: {', '.join(filters[:5])}")
        if time_period:
            lines.append(f"  11. Time period filter: {time_period}")

        return "\n".join(lines)

    def get_prompt(self) -> str:
        return _get_service_prompt("user_prompt_enhancer")


# ─────────────────────────────────────────────────────────────────────────────
# 4. Query Validator Service
# ─────────────────────────────────────────────────────────────────────────────

class QueryValidatorService:
    """
    Service 4: Validate SQL queries by test-executing via icap-postgres-mcp.
    On failure, use LLM sub-agent to repair and retry.

    Shared by all 3 builders. Wraps the standalone QueryValidator with
    service-level interface for consistent integration.
    """

    async def validate_query(
        self,
        sql: str,
        schema_metadata: Dict[str, Any],
        max_attempts: int = 3,
    ) -> Dict[str, Any]:
        """
        Validate + auto-fix SQL. Returns structured validation result.

        Args:
            sql:             SQL query to validate
            schema_metadata: Workspace schema for LLM fix context
            max_attempts:    Max repair attempts (default 3)

        Returns:
            {
                is_valid:        bool
                final_sql:       str (possibly repaired)
                issues:          list of error messages encountered
                risk_level:      low | medium | high
                fix_applied:     bool
            }
        """
        from backend.services.studio.query_validator import query_validator
        final_sql, is_valid, errors = await query_validator.validate_and_fix(
            sql=sql,
            schema_metadata=schema_metadata,
            max_attempts=max_attempts,
        )

        # Risk assessment
        sql_upper = sql.upper()
        if any(kw in sql_upper for kw in ("DROP", "DELETE", "UPDATE", "INSERT", "TRUNCATE")):
            risk_level = "high"
        elif "SELECT *" in sql_upper:
            risk_level = "medium"
        else:
            risk_level = "low"

        return {
            "is_valid": is_valid,
            "final_sql": final_sql,
            "issues": errors,
            "risk_level": risk_level,
            "fix_applied": final_sql != sql,
        }

    def get_prompt(self) -> str:
        return _get_service_prompt("query_validator")


# ─────────────────────────────────────────────────────────────────────────────
# 5. Execute Agent Query Service
# ─────────────────────────────────────────────────────────────────────────────

class ExecuteAgentQueryService:
    """
    Service 5: Execute validated SQL against customer databases via
    icap-postgres-mcp. Applies column filtering and row limiting.

    Shared by all 3 builders. The primary execution path for agent data retrieval.
    """

    async def execute_query(
        self,
        sql: str,
        schema_metadata: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Execute SQL via icap-postgres-mcp and return filtered, structured results.

        Args:
            sql:             SQL query to execute (LIMIT 10 enforced)
            schema_metadata: Used for column filtering context

        Returns:
            {
                columns:          list of column names
                rows:             list of row lists
                row_count:        int
                execution_time_ms: int
                filtered_columns: columns that were excluded
            }
        """
        result = await agent_builder_mcp_client.execute_sql(sql)

        # Apply column filtering if schema is available
        if schema_metadata and result.get("columns"):
            filtered_cols, filtered_rows = self._filter_columns(
                result["columns"],
                result["rows"],
                schema_metadata,
            )
            return {
                **result,
                "columns": filtered_cols,
                "rows": filtered_rows,
                "row_count": len(filtered_rows),
                "filtered_columns": [
                    c for c in result["columns"] if c not in filtered_cols
                ],
            }

        return {**result, "filtered_columns": []}

    def _filter_columns(
        self,
        columns: List[str],
        rows: List[List],
        schema_metadata: Dict[str, Any],
    ) -> Tuple[List[str], List[List]]:
        """Remove non-display columns using schema type info + heuristics."""
        NON_DISPLAY = {"uuid", "jsonb", "json", "bytea"}
        INTERNAL = re.compile(r"^id$|_id$|^tenant_|^workspace_|^created_by$|^updated_by$|^deleted_")

        views = schema_metadata.get("views", {})
        # Build a flat col→type lookup across all views
        col_types: Dict[str, str] = {}
        for view_info in views.values():
            for col_name, col_info in view_info.get("columns", {}).items():
                ct = col_info.get("type", "") if isinstance(col_info, dict) else str(col_info)
                col_types[col_name] = ct.lower().strip()

        keep_indices = []
        kept_cols = []
        for i, col in enumerate(columns):
            col_type = col_types.get(col, "")
            # Skip known non-display types
            if col_type in NON_DISPLAY:
                continue
            # Skip internal uuid columns
            if col_type == "uuid" and INTERNAL.search(col.lower()):
                continue
            keep_indices.append(i)
            kept_cols.append(col)

        filtered_rows = [
            [row[i] for i in keep_indices if i < len(row)]
            for row in rows
        ]
        return kept_cols, filtered_rows

    def get_prompt(self) -> str:
        return _get_service_prompt("execute_agent_query")


# ─────────────────────────────────────────────────────────────────────────────
# 6. Table Representation Creator
# ─────────────────────────────────────────────────────────────────────────────

class TableRepresentationCreator:
    """
    Service 6: Transform raw query results into business-friendly table data.

    Formats column headers, values, and ordering for professional display.
    Shared by all 3 builders for consistent table output.
    """

    def create_table_data(
        self,
        columns: List[str],
        rows: List[List],
        schema_metadata: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Create business-friendly table representation from query results.

        Args:
            columns:         Raw column names from query
            rows:            Raw row data (list of lists)
            schema_metadata: Used for column type context

        Returns:
            {
                formatted_columns: [{"key": str, "label": str, "type": str}]
                formatted_rows:    list of dicts with formatted values
                column_types:      {col_name: display_type}
                display_config:    rendering hints for frontend
            }
        """
        formatted_columns = [
            {"key": col, "label": self._format_column_label(col), "type": "text"}
            for col in columns
        ]

        formatted_rows = []
        for row in rows:
            row_dict = {}
            for i, col in enumerate(columns):
                val = row[i] if i < len(row) else None
                row_dict[col] = self._format_value(val, col)
            formatted_rows.append(row_dict)

        return {
            "formatted_columns": formatted_columns,
            "formatted_rows": formatted_rows,
            "column_types": {col: "text" for col in columns},
            "display_config": {
                "sortable": True,
                "paginate": False,
                "highlight_anomalies": True,
                "row_count": len(formatted_rows),
            },
        }

    def _format_column_label(self, col_name: str) -> str:
        """Convert snake_case column name to Title Case label."""
        label = col_name.replace("_", " ").title()
        # Expand common abbreviations
        abbrevs = {
            " Amt": " Amount",
            " Qty": " Quantity",
            " Pct": " Percentage",
            " Id ": " ID ",
            " Dt ": " Date ",
            "Ytd": "Year to Date",
            "Mtd": "Month to Date",
        }
        for abbr, full in abbrevs.items():
            label = label.replace(abbr, full)
        return label.strip()

    def _format_value(self, value: Any, col_name: str) -> Any:
        """Format a single cell value for display."""
        if value is None:
            return "-"
        if isinstance(value, bool):
            return "Yes" if value else "No"
        if isinstance(value, str):
            # Capitalize status values
            status_vals = {"pending", "approved", "rejected", "active", "inactive",
                           "completed", "failed", "cancelled", "draft"}
            if value.lower() in status_vals:
                return value.capitalize()
            return value
        if isinstance(value, (int, float)):
            col_lower = col_name.lower()
            # Monetary columns: format with 2 decimals
            if any(kw in col_lower for kw in ("amount", "total", "cost", "price", "value", "revenue", "balance")):
                return round(float(value), 2)
            return value
        return value

    def get_prompt(self) -> str:
        return _get_service_prompt("table_creator")


# ─────────────────────────────────────────────────────────────────────────────
# 7. Summary Generator Service
# ─────────────────────────────────────────────────────────────────────────────

class SummaryGeneratorService:
    """
    Service 7: Generate concise executive-level business summaries from
    query results using LLM + rich prompts from workflow metadata.

    Shared by all 3 builders.
    """

    def __init__(self) -> None:
        self._litellm_url = getattr(settings, "litellm_proxy_url", None)
        self._litellm_key = getattr(settings, "litellm_master_key", None)
        self._model = getattr(settings, "openai_model", "gpt-4o-mini")

    async def generate_summary(
        self,
        columns: List[str],
        rows: List[List],
        row_count: int,
        agent_context: Dict[str, Any],
        custom_prompt: Optional[str] = None,
    ) -> str:
        """
        Generate an executive summary using LLM.

        Args:
            columns:       Display column names
            rows:          Display rows (already filtered/formatted)
            row_count:     Total rows returned by query
            agent_context: {user_input, engine_type, agent_name, intent_objective}
            custom_prompt: Override from workflow.metadata["prompts"]["summary_prompt"]

        Returns:
            Summary string (max ~150 words)
        """
        sample = [dict(zip(columns, row)) for row in rows[:5]]
        safe_sample = self._make_safe(sample)
        cols_str = ", ".join(columns[:15])

        if custom_prompt:
            system_prompt = "You are a senior business intelligence analyst. Generate clear, concise executive summaries from data."
            user_message = (
                custom_prompt
                .replace("{row_count}", str(row_count))
                .replace("{columns}", cols_str)
            )
            user_message += f"\n\nData sample ({len(sample)} rows):\n{json.dumps(safe_sample, indent=2)}"
        else:
            objective = agent_context.get("intent_objective") or agent_context.get("user_input", "Data analysis")
            system_prompt = _get_service_prompt("summary_generator") or (
                "You are a senior business intelligence analyst. Summarize data results for business executives."
            )
            user_message = (
                f"Summarize these query results for a business stakeholder.\n\n"
                f"Objective: {objective}\n"
                f"Total rows: {row_count} | Columns: {cols_str}\n\n"
                f"Sample data:\n{json.dumps(safe_sample, indent=2)}\n\n"
                f"Write a direct, quantified 2-3 sentence executive summary."
            )

        try:
            return await self._call_llm(system_prompt, user_message, temperature=0.4, max_tokens=300)
        except Exception as exc:
            logger.warning(f"SummaryGeneratorService LLM call failed: {exc}")
            return f"Query returned {row_count} row(s) across {len(columns)} columns."

    async def _call_llm(self, system: str, user: str, temperature: float = 0.5, max_tokens: int = 500) -> str:
        base_url = self._litellm_url or "https://api.openai.com/v1"
        api_key = self._litellm_key or getattr(settings, "openai_api_key", "")
        payload = {
            "model": self._model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(
                f"{base_url}/chat/completions",
                json=payload,
                headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
            )
            resp.raise_for_status()
            return resp.json()["choices"][0]["message"]["content"].strip()

    @staticmethod
    def _make_safe(data: Any) -> Any:
        """Recursively make data JSON-serializable."""
        from decimal import Decimal
        import uuid
        from datetime import datetime, date
        if isinstance(data, dict):
            return {k: SummaryGeneratorService._make_safe(v) for k, v in data.items()}
        if isinstance(data, list):
            return [SummaryGeneratorService._make_safe(i) for i in data]
        if isinstance(data, Decimal):
            return float(data)
        if isinstance(data, (uuid.UUID,)):
            return str(data)
        if isinstance(data, (datetime, date)):
            return data.isoformat()
        if isinstance(data, bytes):
            return data.hex()
        return data

    def get_prompt(self) -> str:
        return _get_service_prompt("summary_generator")


# ─────────────────────────────────────────────────────────────────────────────
# 8. Insight Generator Service
# ─────────────────────────────────────────────────────────────────────────────

class InsightGeneratorService:
    """
    Service 8: Generate analytical insights, pattern recognition findings,
    anomaly alerts, and strategic recommendations from query results.

    Shared by all 3 builders.
    """

    def __init__(self) -> None:
        self._summary_svc = SummaryGeneratorService()

    async def generate_insights(
        self,
        columns: List[str],
        rows: List[List],
        row_count: int,
        agent_context: Dict[str, Any],
        custom_prompt: Optional[str] = None,
        anomaly_prompt: Optional[str] = None,
    ) -> List[str]:
        """
        Generate business insights from query results using LLM.

        Returns list of insight strings (3-5 items).
        """
        if not rows or not columns:
            return []

        sample = [dict(zip(columns, row)) for row in rows[:10]]
        safe_sample = SummaryGeneratorService._make_safe(sample)
        objective = agent_context.get("intent_objective") or agent_context.get("user_input", "Data analysis")
        engine_type = agent_context.get("engine_type", "report")
        cols_str = ", ".join(columns[:15])

        if custom_prompt:
            system_prompt = "You are a senior data analyst generating business insights. Return JSON: {\"insights\": [\"...\"]}"
            user_message = (
                custom_prompt
                .replace("{row_count}", str(row_count))
                .replace("{column_count}", str(len(columns)))
                .replace("{agent_type}", engine_type)
                .replace("{user_request}", objective)
            )
            user_message += (
                f"\n\nData ({row_count} rows, columns: {cols_str}):\n"
                f"{json.dumps(safe_sample, indent=2)}\n\n"
                f"Return JSON: {{\"insights\": [\"insight1\", \"insight2\", \"insight3\"]}}"
            )
        else:
            system_prompt = (
                _get_service_prompt("insight_generator")
                or "You are a data analyst generating business insights. Return JSON with insights array."
            )
            user_message = (
                f"Context: {engine_type} agent | Objective: {objective}\n"
                f"Data ({row_count} rows, {len(columns)} columns): {cols_str}\n\n"
                f"{json.dumps(safe_sample, indent=2)}\n\n"
                f"Provide 3-5 specific, quantified business insights.\n"
                f"Return JSON: {{\"insights\": [\"insight1\", \"insight2\", \"insight3\"]}}"
            )

        try:
            response = await self._summary_svc._call_llm(
                system_prompt, user_message, temperature=0.5, max_tokens=600
            )
            # Parse JSON insights
            json_match = re.search(r'\{.*"insights"\s*:\s*\[.*?\]\s*\}', response, re.DOTALL)
            if json_match:
                parsed = json.loads(json_match.group())
                insights = parsed.get("insights", [])
                if isinstance(insights, list):
                    return [str(i) for i in insights[:5]]

            # Fallback: bullet point extraction
            lines = [
                line.strip().lstrip("•-*123456789. ")
                for line in response.split("\n")
                if line.strip() and len(line.strip()) > 15
            ]
            return lines[:5]
        except Exception as exc:
            logger.warning(f"InsightGeneratorService LLM call failed: {exc}")
            return []

    async def detect_anomalies(
        self,
        columns: List[str],
        rows: List[List],
        anomaly_prompt: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """
        Detect statistical anomalies and data quality issues.

        Returns list of anomaly dicts: {column, description, severity, recommendation}
        """
        if not rows or not columns or len(rows) < 3:
            return []

        try:
            import statistics as _stats
            anomalies = []

            for i, col in enumerate(columns):
                values = [row[i] for row in rows if i < len(row) and row[i] is not None]
                numeric_vals = []
                for v in values:
                    try:
                        numeric_vals.append(float(v))
                    except (ValueError, TypeError):
                        pass

                if len(numeric_vals) >= 3:
                    mean = _stats.mean(numeric_vals)
                    try:
                        stdev = _stats.stdev(numeric_vals)
                        if stdev > 0:
                            for val in numeric_vals:
                                z = abs(val - mean) / stdev
                                if z > 2.5:
                                    anomalies.append({
                                        "column": col,
                                        "description": f"Value {val:.2f} is {z:.1f} standard deviations from mean {mean:.2f}",
                                        "severity": "critical" if z > 3 else "warning",
                                        "impact": f"Potential outlier in {col}",
                                        "recommendation": f"Investigate why {col}={val:.2f} deviates significantly",
                                    })
                    except _stats.StatisticsError:
                        pass

            return anomalies[:10]
        except Exception as exc:
            logger.warning(f"Anomaly detection failed: {exc}")
            return []

    def get_prompt(self) -> str:
        return _get_service_prompt("insight_generator")

    def get_anomaly_prompt(self) -> str:
        return _get_service_prompt("insight_generator", "anomaly_prompt")


# ─────────────────────────────────────────────────────────────────────────────
# 9. Visual Chart Generator Service
# ─────────────────────────────────────────────────────────────────────────────

class VisualChartGeneratorService:
    """
    Service 9: Select optimal chart types and build Recharts-compatible
    chart data for business visualization.

    Shared by all 3 builders. Always produces exactly 3 charts.
    """

    def build_chart_data(
        self,
        chart_preferences: List[Dict[str, Any]],
        columns: List[str],
        rows: List[List],
    ) -> List[Dict[str, Any]]:
        """
        Transform query results into Recharts-compatible chart data.

        Args:
            chart_preferences: From workflow.metadata["visualization"]["chart_preferences"]
            columns:           Display column names
            rows:              Display row data (list of lists)

        Returns:
            List of chart dicts: [{type, title, subtitle, data, config}]
        """
        if not rows or not columns:
            return []

        row_dicts = [dict(zip(columns, row)) for row in rows]

        chart_data: List[Dict[str, Any]] = []
        for pref in chart_preferences[:3]:
            chart_type = pref.get("type", "bar")
            data: List[Dict[str, Any]] = []

            if chart_type == "pie":
                data_key = pref.get("data_key")
                name_key = pref.get("name_key")
                if data_key and data_key in columns and name_key and name_key in columns:
                    data = [
                        {"name": str(r.get(name_key, "")), "value": r.get(data_key, 0)}
                        for r in row_dicts
                        if r.get(data_key) is not None
                    ]
                else:
                    data = row_dicts[:10]
            else:
                # Bar / Line / Area / Scatter
                x_key = pref.get("x_key")
                y_keys = pref.get("y_keys", [])
                if x_key and x_key in columns:
                    data = [
                        {
                            x_key: str(r.get(x_key, "")),
                            **{yk: self._safe_num(r.get(yk)) for yk in y_keys if yk in columns},
                        }
                        for r in row_dicts
                    ]
                else:
                    data = row_dicts[:10]

            chart_data.append({
                "type": chart_type,
                "title": pref.get("title", "Chart"),
                "subtitle": pref.get("subtitle", ""),
                "data": data,
                "config": {k: v for k, v in pref.items() if k not in ("type", "title", "subtitle")},
            })

        return chart_data

    @staticmethod
    def _safe_num(value: Any) -> Any:
        """Convert value to number for chart Y-axis, or 0 if not numeric."""
        if value is None:
            return 0
        try:
            return float(value)
        except (ValueError, TypeError):
            return 0

    def get_prompt(self) -> str:
        return _get_service_prompt("chart_generator")

    def get_narration_prompt(self) -> str:
        return _get_service_prompt("chart_generator", "narration_prompt")


# ─────────────────────────────────────────────────────────────────────────────
# Convenience wrapper: all 9 services in one object
# ─────────────────────────────────────────────────────────────────────────────

class AgentServices:
    """
    Convenience wrapper providing access to all 9 shared agent services.

    Used by builders and utility code that needs multiple services.

    Example:
        services = AgentServices()
        kw = services.semantic_word_picker.extract_keywords(user_input)
        views = services.db_view_picker.find_relevant_views(kw, schema)
    """

    def __init__(self) -> None:
        self.semantic_word_picker = SemanticWordPickerService()
        self.db_view_picker = DBViewPickerService()
        self.user_prompt_enhancer = UserPromptEnhancerService()
        self.query_validator = QueryValidatorService()
        self.execute_agent_query = ExecuteAgentQueryService()
        self.table_creator = TableRepresentationCreator()
        self.summary_generator = SummaryGeneratorService()
        self.insight_generator = InsightGeneratorService()
        self.chart_generator = VisualChartGeneratorService()

    def get_all_prompts(self) -> Dict[str, str]:
        """Return a dict of {service_name: prompt} for all 9 services."""
        return {
            "semantic_word_picker": self.semantic_word_picker.get_prompt(),
            "db_view_picker": self.db_view_picker.get_prompt(),
            "user_prompt_enhancer": self.user_prompt_enhancer.get_prompt(),
            "query_validator": self.query_validator.get_prompt(),
            "execute_agent_query": self.execute_agent_query.get_prompt(),
            "table_creator": self.table_creator.get_prompt(),
            "summary_generator": self.summary_generator.get_prompt(),
            "insight_generator": self.insight_generator.get_prompt(),
            "chart_generator": self.chart_generator.get_prompt(),
        }


# ─────────────────────────────────────────────────────────────────────────────
# Shared singleton — import this in builders and API code
# ─────────────────────────────────────────────────────────────────────────────

agent_services = AgentServices()
