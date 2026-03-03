"""
Rich Workflow Builder
---------------------
Builds the complete workflow_definition JSON stored in the agents table.

The rich workflow JSON is stored in AgentWorkflow.metadata and contains:
  - All agent prompts (summary, insights, anomaly, chart narration)
  - Visualization configuration (chart types, axis keys, colors)
  - Full workflow graph (nodes + edges per the architecture plan)
  - Smart SQL metadata (main view, joined views, columns)
  - Agent context (engine type, creation timestamp)

Usage:
    from backend.services.studio.rich_workflow_builder import RichWorkflowBuilder

    builder = RichWorkflowBuilder()
    metadata = builder.build(
        user_input="I want an invoice report",
        engine_type="report",
        sql_query="SELECT ...",
        main_view="icap_invoice_full",
        joined_views=["icap_document_full"],
        columns_used=["invoice_number", "amount", ...],
        schema_metadata=workspace.schema_metadata,
    )
"""

import json
import logging
import os
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)

# Path to the default prompts JSON file
_PROMPTS_FILE = os.path.join(
    os.path.dirname(__file__),
    "../../api/templates/default_agent_prompts.json",
)

# Recharts color palette
_CHART_COLORS = [
    "#4F46E5",  # indigo
    "#7C3AED",  # violet
    "#EC4899",  # pink
    "#10B981",  # emerald
    "#F59E0B",  # amber
    "#EF4444",  # red
    "#3B82F6",  # blue
    "#8B5CF6",  # purple
]

# Column keywords that indicate numeric/measure columns (good for Y axis / pie values)
_NUMERIC_KEYWORDS = (
    "amount",
    "total",
    "count",
    "sum",
    "value",
    "price",
    "cost",
    "quantity",
    "qty",
    "balance",
    "revenue",
    "profit",
    "score",
    "rate",
    "percent",
    "pct",
)

# Column keywords that indicate categorical/dimension columns (good for X axis / pie names)
_CATEGORY_KEYWORDS = (
    "name",
    "type",
    "status",
    "category",
    "code",
    "number",
    "ref",
    "vendor",
    "document",
    "invoice",
)

# Column keywords that indicate date/time columns (good for time-series X axis)
_DATE_KEYWORDS = (
    "date",
    "created_at",
    "updated_at",
    "due_date",
    "issued_at",
    "posted_at",
    "timestamp",
    "period",
    "month",
    "year",
)


class RichWorkflowBuilder:
    """
    Builds the complete metadata dict stored inside AgentWorkflow.metadata.

    This metadata drives:
    - Agent execution (prompts for summary/insight generation)
    - Frontend rendering (chart configurations, table settings)
    - Workflow graph visualization (nodes/edges)
    """

    def __init__(self, prompts_file: Optional[str] = None) -> None:
        self._prompts = self._load_prompts(prompts_file or _PROMPTS_FILE)

    def build(
        self,
        user_input: str,
        engine_type: str,
        sql_query: str,
        main_view: str,
        joined_views: List[str],
        columns_used: List[str],
        schema_metadata: Dict[str, Any],
        agent_name: Optional[str] = None,
        validated: bool = False,
    ) -> Dict[str, Any]:
        """
        Build the complete rich metadata dict for an agent.

        This is stored in AgentWorkflow.metadata and accessible via
        workflow.metadata["prompts"], workflow.metadata["visualization"], etc.

        Returns:
            metadata dict ready for storage in the agents.workflow_definition JSONB field
        """
        engine_type = engine_type.lower()
        builder_prompts = self._prompts.get("builders", {}).get(engine_type, {})
        service_prompts = self._prompts.get("services", {})
        agent_name = agent_name or f"{engine_type.title()} Agent"

        # Build chart suggestions from column analysis
        chart_preferences = self._suggest_charts(columns_used, engine_type)

        metadata = {
            # ── Core context ──────────────────────────────────────────────
            "engine_type": engine_type,
            "agent_name": agent_name,
            "user_input": user_input,
            "validated": validated,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "source": "smart_sql_pipeline",

            # ── Smart SQL metadata ────────────────────────────────────────
            "smart_sql": {
                "main_view": main_view,
                "joined_views": joined_views,
                "columns_used": columns_used,
                "join_count": len(joined_views),
            },

            # ── Agent prompts (used during execution) ─────────────────────
            "prompts": self._build_prompts_section(
                builder_prompts=builder_prompts,
                service_prompts=service_prompts,
                engine_type=engine_type,
                agent_name=agent_name,
                user_input=user_input,
                columns_used=columns_used,
            ),

            # ── Visualization configuration ───────────────────────────────
            "visualization": {
                "show_table": True,
                "chart_count": 3,
                "chart_preferences": chart_preferences,
                "table_config": {
                    "sortable": True,
                    "paginate": False,
                    "highlight_anomalies": True,
                },
            },

            # ── Workflow graph (nodes + edges) ────────────────────────────
            "workflow": self._build_workflow_graph(engine_type, service_prompts),

            # ── Builder info ──────────────────────────────────────────────
            "builder": {
                "name": builder_prompts.get("name", f"{engine_type.title()} Builder"),
                "description": builder_prompts.get("builder_description", ""),
                "output_focus": builder_prompts.get("output_focus", ""),
            },
        }

        return metadata

    # ──────────────────────────────────────────────────────────────────────────
    # Prompts section
    # ──────────────────────────────────────────────────────────────────────────

    def _build_prompts_section(
        self,
        builder_prompts: Dict[str, Any],
        service_prompts: Dict[str, Any],
        engine_type: str,
        agent_name: str,
        user_input: str,
        columns_used: List[str],
    ) -> Dict[str, str]:
        """Build the prompts dictionary used during agent execution."""
        summary_svc = service_prompts.get("summary_generator", {})
        insight_svc = service_prompts.get("insight_generator", {})
        chart_svc = service_prompts.get("chart_generator", {})
        table_svc = service_prompts.get("table_creator", {})

        cols_str = ", ".join(columns_used[:20]) if columns_used else "unknown"
        row_count_placeholder = "{row_count}"
        col_count_placeholder = str(len(columns_used))

        # Interpolate runtime placeholders into prompts
        summary_prompt = summary_svc.get("prompt", "Summarize the following data: {data}")
        summary_prompt = (
            summary_prompt
            .replace("{agent_type}", engine_type)
            .replace("{agent_name}", agent_name)
            .replace("{user_request}", user_input)
            .replace("{columns}", cols_str)
            .replace("{row_count}", row_count_placeholder)
        )

        insight_prompt = insight_svc.get("prompt", "Generate insights from: {data}")
        insight_prompt = (
            insight_prompt
            .replace("{agent_type}", engine_type)
            .replace("{user_request}", user_input)
            .replace("{row_count}", row_count_placeholder)
            .replace("{column_count}", col_count_placeholder)
        )

        anomaly_prompt = insight_svc.get(
            "anomaly_prompt",
            "Detect anomalies in the following data: {data}"
        )

        chart_narration_prompt = chart_svc.get(
            "narration_prompt",
            "Describe the chart showing: {chart_title}"
        )

        table_prompt = table_svc.get("prompt", "Format the table data: {data}")

        return {
            "main_agent_prompt": builder_prompts.get("main_prompt", ""),
            "summary_prompt": summary_prompt,
            "insight_prompt": insight_prompt,
            "anomaly_prompt": anomaly_prompt,
            "chart_narration_prompt": chart_narration_prompt,
            "table_representation_prompt": table_prompt,
        }

    # ──────────────────────────────────────────────────────────────────────────
    # Chart suggestion engine
    # ──────────────────────────────────────────────────────────────────────────

    def _suggest_charts(
        self,
        columns_used: List[str],
        engine_type: str,
    ) -> List[Dict[str, Any]]:
        """
        Suggest 3 chart configurations based on the columns in the result set.

        Logic:
        - Find numeric/measure columns (for Y axis / pie values)
        - Find categorical columns (for X axis / pie names)
        - Find date/time columns (for time-series X axis)
        - Assign chart types appropriately:
          1. Bar chart: category vs measure
          2. Line chart: date vs measure (or fallback to bar)
          3. Pie chart: category distribution
        """
        cols_lower = {c.lower(): c for c in columns_used}
        numeric_cols = [
            c for cl, c in cols_lower.items()
            if any(kw in cl for kw in _NUMERIC_KEYWORDS)
        ]
        category_cols = [
            c for cl, c in cols_lower.items()
            if any(kw in cl for kw in _CATEGORY_KEYWORDS)
        ]
        date_cols = [
            c for cl, c in cols_lower.items()
            if any(kw in cl for kw in _DATE_KEYWORDS)
        ]

        # Fallback: use first few columns if no matches
        if not numeric_cols and len(columns_used) >= 2:
            numeric_cols = [columns_used[-1]]  # Last column often numeric
        if not category_cols and columns_used:
            category_cols = [columns_used[0]]  # First column often categorical

        # Pick primary candidates
        primary_numeric = numeric_cols[0] if numeric_cols else None
        primary_category = category_cols[0] if category_cols else None
        primary_date = date_cols[0] if date_cols else None

        charts: List[Dict[str, Any]] = []

        # Chart 1: Bar chart — category vs measure
        if primary_category and primary_numeric:
            charts.append({
                "type": "bar",
                "title": f"{primary_numeric.replace('_', ' ').title()} by {primary_category.replace('_', ' ').title()}",
                "subtitle": "Comparison across categories",
                "x_key": primary_category,
                "y_keys": [primary_numeric] + ([numeric_cols[1]] if len(numeric_cols) > 1 else []),
                "colors": _CHART_COLORS[:2],
                "show_legend": True,
                "show_grid": True,
                "show_tooltip": True,
                "unit": self._infer_unit(primary_numeric),
            })
        elif columns_used:
            charts.append({
                "type": "bar",
                "title": "Data Distribution",
                "subtitle": "Key metrics overview",
                "x_key": columns_used[0],
                "y_keys": [columns_used[-1]] if len(columns_used) > 1 else [columns_used[0]],
                "colors": [_CHART_COLORS[0]],
                "show_legend": False,
                "show_grid": True,
                "show_tooltip": True,
                "unit": "",
            })

        # Chart 2: Line chart (time-series) or second bar
        if primary_date and primary_numeric:
            charts.append({
                "type": "line",
                "title": f"{primary_numeric.replace('_', ' ').title()} Over Time",
                "subtitle": "Trend analysis",
                "x_key": primary_date,
                "y_keys": [primary_numeric] + ([numeric_cols[1]] if len(numeric_cols) > 1 else []),
                "colors": [_CHART_COLORS[2], _CHART_COLORS[3]],
                "show_legend": True,
                "show_grid": True,
                "show_tooltip": True,
                "unit": self._infer_unit(primary_numeric),
            })
        elif len(numeric_cols) > 1 and primary_category:
            charts.append({
                "type": "bar",
                "title": f"{numeric_cols[1].replace('_', ' ').title()} Breakdown",
                "subtitle": "Secondary metric comparison",
                "x_key": primary_category,
                "y_keys": [numeric_cols[1]],
                "colors": [_CHART_COLORS[2]],
                "show_legend": False,
                "show_grid": True,
                "show_tooltip": True,
                "unit": self._infer_unit(numeric_cols[1]),
            })
        elif len(charts) > 0 and columns_used:
            # Fallback: area chart
            x = primary_date or primary_category or columns_used[0]
            y = primary_numeric or (columns_used[-1] if len(columns_used) > 1 else columns_used[0])
            charts.append({
                "type": "area",
                "title": f"{y.replace('_', ' ').title()} Trend",
                "subtitle": "Cumulative view",
                "x_key": x,
                "y_keys": [y],
                "colors": [_CHART_COLORS[4]],
                "show_legend": False,
                "show_grid": True,
                "show_tooltip": True,
                "unit": self._infer_unit(y),
            })

        # Chart 3: Pie chart — category distribution
        if primary_category and primary_numeric:
            charts.append({
                "type": "pie",
                "title": f"{primary_category.replace('_', ' ').title()} Distribution",
                "subtitle": "Proportional breakdown",
                "data_key": primary_numeric,
                "name_key": primary_category,
                "colors": _CHART_COLORS,
                "show_legend": True,
                "show_tooltip": True,
                "inner_radius": 40,  # donut style
            })
        elif len(category_cols) > 1 and primary_numeric:
            charts.append({
                "type": "pie",
                "title": f"{category_cols[1].replace('_', ' ').title()} Share",
                "subtitle": "Category breakdown",
                "data_key": primary_numeric,
                "name_key": category_cols[1],
                "colors": _CHART_COLORS,
                "show_legend": True,
                "show_tooltip": True,
                "inner_radius": 40,
            })
        elif columns_used:
            charts.append({
                "type": "pie",
                "title": "Data Composition",
                "subtitle": "Category distribution",
                "data_key": columns_used[-1] if len(columns_used) > 1 else columns_used[0],
                "name_key": columns_used[0],
                "colors": _CHART_COLORS,
                "show_legend": True,
                "show_tooltip": True,
                "inner_radius": 40,
            })

        # Always return exactly 3 charts
        return charts[:3]

    @staticmethod
    def _infer_unit(col_name: str) -> str:
        """Infer display unit from column name."""
        n = col_name.lower()
        if any(kw in n for kw in ("amount", "total", "cost", "price", "value", "revenue", "profit", "balance")):
            return "$"
        if any(kw in n for kw in ("percent", "pct", "rate", "ratio")):
            return "%"
        if any(kw in n for kw in ("count", "qty", "quantity", "number")):
            return ""
        return ""

    # ──────────────────────────────────────────────────────────────────────────
    # Workflow graph
    # ──────────────────────────────────────────────────────────────────────────

    def _build_workflow_graph(
        self,
        engine_type: str,
        service_prompts: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Build the workflow graph (nodes + edges) per the architecture plan.
        Used by the frontend to render the agent creation pipeline.
        """
        builder_node_id = f"{engine_type}_builder"

        nodes = [
            {
                "id": builder_node_id,
                "type": "agent_builder",
                "service": engine_type,
                "label": f"{engine_type.replace('_', ' ').title()} Builder",
                "description": f"Orchestrates the {engine_type} agent creation pipeline",
                "position": {"x": 0, "y": 100},
                "status": "completed",
            },
            {
                "id": "semantic_word_picker",
                "type": "agent_service",
                "service": "semantic_word_picker",
                "label": "Semantic Word Picker",
                "description": service_prompts.get("semantic_word_picker", {}).get(
                    "description", "Extracts keywords and concepts from user prompts"
                ),
                "position": {"x": 220, "y": 0},
                "status": "completed",
            },
            {
                "id": "db_view_picker",
                "type": "agent_service",
                "service": "db_view_picker",
                "label": "DB View Picker",
                "description": service_prompts.get("db_view_picker", {}).get(
                    "description", "Selects relevant database views"
                ),
                "position": {"x": 440, "y": 0},
                "status": "completed",
            },
            {
                "id": "smart_sql_builder",
                "type": "agent_service",
                "service": "smart_sql_builder",
                "label": "Smart SQL Builder",
                "description": "Builds JOINed SQL with explicit columns, UUID FK detection, LIMIT 10",
                "position": {"x": 660, "y": 0},
                "status": "completed",
            },
            {
                "id": "query_validator",
                "type": "agent_service",
                "service": "query_validator",
                "label": "Query Validator",
                "description": service_prompts.get("query_validator", {}).get(
                    "description", "Validates query via MCP, LLM fixes errors"
                ),
                "position": {"x": 880, "y": 0},
                "status": "completed",
            },
            {
                "id": "execute_query",
                "type": "agent_service",
                "service": "execute_agent_query",
                "label": "Execute Query",
                "description": service_prompts.get("execute_agent_query", {}).get(
                    "description", "Executes query via icap-postgres-mcp"
                ),
                "position": {"x": 880, "y": 200},
                "status": "pending",
            },
            {
                "id": "table_creator",
                "type": "agent_service",
                "service": "table_creator",
                "label": "Table Creator",
                "description": service_prompts.get("table_creator", {}).get(
                    "description", "Creates business-friendly table"
                ),
                "position": {"x": 1100, "y": 100},
                "status": "pending",
            },
            {
                "id": "summary_generator",
                "type": "agent_service",
                "service": "summary_generator",
                "label": "Summary Generator",
                "description": service_prompts.get("summary_generator", {}).get(
                    "description", "Generates executive summary"
                ),
                "position": {"x": 1100, "y": 0},
                "status": "pending",
            },
            {
                "id": "insight_generator",
                "type": "agent_service",
                "service": "insight_generator",
                "label": "Insight Generator",
                "description": service_prompts.get("insight_generator", {}).get(
                    "description", "Generates analytical insights"
                ),
                "position": {"x": 1100, "y": 200},
                "status": "pending",
            },
            {
                "id": "chart_generator",
                "type": "agent_service",
                "service": "chart_generator",
                "label": "Chart Generator",
                "description": service_prompts.get("chart_generator", {}).get(
                    "description", "Creates chart configurations"
                ),
                "position": {"x": 1100, "y": 300},
                "status": "pending",
            },
        ]

        edges = [
            {"id": "e1", "source": builder_node_id, "target": "semantic_word_picker"},
            {"id": "e2", "source": "semantic_word_picker", "target": "db_view_picker"},
            {"id": "e3", "source": "db_view_picker", "target": "smart_sql_builder"},
            {"id": "e4", "source": "smart_sql_builder", "target": "query_validator"},
            {"id": "e5", "source": "query_validator", "target": "execute_query"},
            {"id": "e6", "source": "execute_query", "target": "table_creator"},
            {"id": "e7", "source": "execute_query", "target": "summary_generator"},
            {"id": "e8", "source": "execute_query", "target": "insight_generator"},
            {"id": "e9", "source": "execute_query", "target": "chart_generator"},
        ]

        return {"nodes": nodes, "edges": edges}

    # ──────────────────────────────────────────────────────────────────────────
    # Prompts loader
    # ──────────────────────────────────────────────────────────────────────────

    @staticmethod
    def _load_prompts(path: str) -> Dict[str, Any]:
        """Load the default_agent_prompts.json file."""
        try:
            resolved = os.path.normpath(
                os.path.join(os.path.dirname(__file__), path)
            ) if not os.path.isabs(path) else path
            if not os.path.isabs(path):
                # Try the declared path relative to this file
                resolved = os.path.normpath(
                    os.path.join(os.path.dirname(__file__), "../../api/templates/default_agent_prompts.json")
                )
            with open(resolved, encoding="utf-8") as f:
                data = json.load(f)
            logger.info(f"RichWorkflowBuilder: loaded prompts from {resolved}")
            return data
        except Exception as exc:
            logger.warning(f"RichWorkflowBuilder: could not load prompts file: {exc}")
            return {}
