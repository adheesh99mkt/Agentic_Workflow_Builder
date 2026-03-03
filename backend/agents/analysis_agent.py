"""
Enhanced Analysis Agent Engine - Production Ready
Performs intelligent data analysis with rule evaluation, anomaly detection, and insights.

Pipeline mirrors Report Agent structure (independent implementation):
  create_agent:
    1. Extract analysis intent (confidence + ambiguities)
    2. Match analysis entities to DB schema
    3. Generate data-extraction SQL
    4. Validate SQL → regenerate with feedback on failure
    5. Define analysis rules (LLM-driven)
    6. Generate natural-language explanation
    7. Suggest charts
  execute_agent:
    - Execute SQL with retry logic
    - LLM SQL error correction on syntax failures
    - Statistical analysis (rules, anomalies, quality, trends)
    - AI-powered insights + result summary
"""

from backend.agents.base import AgentEngine, AgentContext, AgentWorkflow, AgentExecutionResult
from backend.adapters.base import DBReaderConfig, QueryResult
from backend.adapters.postgres import PostgresReader
from backend.adapters.mysql import MySQLReader
from backend.utils.db_helpers import get_decrypted_db_config
from typing import Dict, Any, List, Optional
from backend.config import settings
from backend.agents.visualization_planner import get_visualization_planner
from backend.services.developer.openai_client import get_openai_client
from backend.services.studio.mcp_memory import mcp_memory_service
from decimal import Decimal
import json
import logging
import time
import statistics

logger = logging.getLogger(__name__)


class AnalysisAgentEngine(AgentEngine):
    """
    Enhanced Analysis Agent Engine

    Unique features vs Report Agent:
    - Statistical anomaly detection (Z-score)
    - Rule-based threshold monitoring
    - Data quality scoring
    - Trend detection in time-series
    - Risk scoring
    - AI-powered narrative insights

    Pipeline structure mirrors Report Agent but is fully independent.
    Changes to Report Agent do NOT affect this engine.
    """

    def __init__(self):
        super().__init__(engine_type="analysis", version="2.0")
        self.max_retries = 2

    # =========================================================
    # CREATE AGENT — 7-step pipeline (parallel to Report Agent)
    # =========================================================

    async def create_agent(self, context: AgentContext) -> AgentWorkflow:
        """
        Create analysis agent through AI-guided workflow.

        Pipeline:
        1. Extract analysis intent (with confidence + ambiguities)
        2. Match analysis entities to actual DB schema
        3. Generate data-extraction SQL
        4. Validate SQL (3-step); regenerate with feedback on failure
        5. Define analysis rules via LLM
        6. Generate natural-language explanation
        7. Suggest chart types
        """
        logger.info(f"Creating data analysing analysis agent for: {context.user_input}")

        # Step 1: Extract intent with confidence scoring
        intent = await self._extract_analysis_intent(context.user_input, context.schema_metadata)

        # Step 2: Match analysis entities to actual schema columns
        matched_schema = await self._match_analysis_schema(intent, context.schema_metadata)

        # Step 3: Generate SQL using SmartSqlBuilder (views-only, JOIN-aware, LIMIT 10)
        import asyncio as _asyncio
        from backend.services.studio.smart_sql_builder import SmartSqlBuilder as _SmartSqlBuilder
        from backend.services.studio.query_validator import query_validator as _qv
        from backend.services.studio.rich_workflow_builder import RichWorkflowBuilder as _RWB

        _sql_result = _SmartSqlBuilder().build(context.user_input, context.schema_metadata)
        sql_query = _sql_result["sql"]
        _main_view = _sql_result.get("main_view") or ""
        _joined_views = _sql_result.get("joined_views", [])
        _columns_used = _sql_result.get("columns_used", [])
        logger.info(
            f"SmartSqlBuilder: main_view='{_main_view}', "
            f"joins={_sql_result.get('join_count', 0)}, cols={len(_columns_used)}"
        )

        # Fallback to LLM if SmartSqlBuilder produced placeholder
        if not _sql_result.get("success") or sql_query.strip().upper().startswith("SELECT 1"):
            db_type = (
                get_decrypted_db_config(context.db_config).get("type", "postgresql").lower()
                if context.db_config else "postgresql"
            )
            sql_query = await self._generate_analysis_sql(
                intent, matched_schema, context.schema_metadata, db_type
            )
            logger.info("LLM fallback SQL generated for analysis agent")

        # Step 4a: Validate + auto-fix via QueryValidator (MCP test-exec + LLM repair)
        _sql_validated = False
        _sql_errors: list = []
        try:
            sql_query, _sql_validated, _sql_errors = await _asyncio.wait_for(
                _qv.validate_and_fix(sql_query, context.schema_metadata),
                timeout=25.0,
            )
            logger.info(f"QueryValidator: valid={_sql_validated}, errors={len(_sql_errors)}")
        except _asyncio.TimeoutError:
            logger.warning("QueryValidator timed out — proceeding with unvalidated SQL")
        except Exception as _qve:
            logger.warning(f"QueryValidator error (non-blocking): {_qve}")

        # Step 4b: Static validation with error feedback
        validation = await self._validate_analysis_sql(sql_query, context.db_config)
        if not validation["valid"]:
            db_type = (
                get_decrypted_db_config(context.db_config).get("type", "postgresql").lower()
                if context.db_config else "postgresql"
            )
            sql_query = await self._regenerate_analysis_sql_with_feedback(
                intent, matched_schema, validation["errors"], context.schema_metadata, db_type
            )
            validation = await self._validate_analysis_sql(sql_query, context.db_config)

        # Step 5: Define analysis rules via LLM
        rules = await self._define_analysis_rules(intent, matched_schema)

        # Step 6: Generate natural-language explanation
        explanation = await self._generate_analysis_explanation(
            intent, rules, validation.get("preview_data")
        )

        # Step 7: Build rich workflow metadata (prompts + charts + workflow graph)
        _rich_metadata = _RWB().build(
            user_input=context.user_input,
            engine_type="analysis",
            sql_query=sql_query,
            main_view=_main_view,
            joined_views=_joined_views,
            columns_used=_columns_used,
            schema_metadata=context.schema_metadata,
            agent_name=context.user_input[:60],
            validated=_sql_validated or validation.get("valid", False),
        )
        # Merge legacy analysis-specific fields
        _rich_metadata["analysis_type"] = intent.get("analysis_type", "general")
        _rich_metadata["matched_schema"] = matched_schema
        _rich_metadata["rules"] = rules
        _rich_metadata["anomaly_config"] = {
            "enabled": True,
            "method": "z_score",
            "z_score_threshold": 3.0,
            "min_data_points": 10,
        }
        _rich_metadata["thresholds"] = {"critical": 90, "warning": 70, "info": 50}
        _rich_metadata["metrics"] = intent.get("metrics", [])
        _rich_metadata["chart_suggestions"] = _rich_metadata.get("visualization", {}).get(
            "chart_preferences", []
        )
        _rich_metadata["estimated_rows"] = validation.get("estimated_rows", 0)
        _rich_metadata["confidence"] = intent.get("confidence", 1.0)

        workflow = AgentWorkflow(
            intent=intent,
            sql_query=sql_query,
            validation_steps=[
                {"step": "smart_sql", "description": "SmartSqlBuilder: JOIN-aware, views-only, LIMIT 10"},
                {"step": "mcp_validation", "description": "Test-executed via icap-postgres-mcp"},
                {"step": "static_guard", "description": "SQL safety and injection checks"},
            ],
            explanation=explanation,
            metadata=_rich_metadata,
        )

        logger.info(f"Analysis agent created: type={intent.get('analysis_type')}, confidence={intent.get('confidence')}")
        return workflow

    # =========================================================
    # EXECUTE AGENT — with retry + LLM SQL correction
    # =========================================================

    async def execute_agent(
        self,
        workflow: AgentWorkflow,
        context: AgentContext,
    ) -> AgentExecutionResult:
        """
        Execute analysis agent with retry logic and LLM error recovery.
        """
        logger.info("Executing analysis agent")

        # Detect placeholder SQL from template agents and regenerate via icap-mcp
        _placeholder_sql = (workflow.sql_query or "").strip()
        if not _placeholder_sql or _placeholder_sql.upper() in ("SELECT 1", "SELECT 1;"):
            logger.info("Detected placeholder SQL — regenerating via icap-mcp / local LLM before execution")
            try:
                from backend.services.studio.enhanced_icap_mcp_client import enhanced_icap_mcp_client
                from backend.services.studio.rate_limit_service import rate_limit_service
                
                # Check rate limit for execution
                if not rate_limit_service.check_rate_limit(context.user_id, 'agent_execution'):
                    logger.warning(f"Rate limit exceeded for user {context.user_id} during agent execution")
                    # Return a helpful error instead of continuing
                    return AgentExecutionResult(
                        success=False,
                        workflow=workflow,
                        error="Rate limit exceeded. Please wait before running agents again.",
                        execution_log={"steps": ["rate_limit_check"], "error": "Too many requests"}
                    )
                
                _intent_text = (
                    workflow.intent.get("objective")
                    or workflow.intent.get("description")
                    or str(workflow.intent)
                    if isinstance(workflow.intent, dict) else str(workflow.intent)
                )
                _filtered = self._filter_relevant_tables(_intent_text, context.schema_metadata)
                workflow.sql_query = await enhanced_icap_mcp_client.generate_sql_with_fallback(
                    query=_intent_text,
                    tenant_id=context.workspace_id,
                    views=_filtered.get("views", {}),
                    fallback_sql="SELECT 1 -- Error: Unable to generate proper SQL, please check schema"  # Fallback if generation fails
                )
                logger.info(f"Placeholder SQL replaced via enhanced icap-mcp: {workflow.sql_query[:80]}…")
            except Exception as _regen_err:
                logger.warning(f"icap-mcp SQL regen failed, falling back to LLM: {_regen_err}")
                try:
                    _intent_obj = workflow.intent if isinstance(workflow.intent, dict) else {}
                    _db_type = get_decrypted_db_config(context.db_config).get("type", "postgresql").lower() if context.db_config else "postgresql"
                    _matched = await self._match_analysis_schema(_intent_obj, context.schema_metadata)
                    workflow.sql_query = await self._generate_analysis_sql(
                        _intent_obj, _matched, context.schema_metadata, _db_type
                    )
                    logger.info(f"Placeholder SQL replaced via LLM: {workflow.sql_query[:80]}…")
                except Exception as _llm_err:
                    logger.error(f"SQL regeneration fully failed: {_llm_err}")

        # Store original SQL for error recovery
        original_sql = workflow.sql_query
        sanitized_sql = self._extract_sql_from_response(workflow.sql_query)
        if sanitized_sql != workflow.sql_query:
            logger.info("Extracted SQL from response wrapper in workflow.sql_query")
            workflow.sql_query = sanitized_sql
            original_sql = sanitized_sql

        retry_count = 0
        last_error = None

        while retry_count <= self.max_retries:
            try:
                db_config_dict = get_decrypted_db_config(context.db_config)
                db_reader = await self._create_db_reader(db_config_dict)

                try:
                    # Execute query — primary via icap-postgres-mcp, fallback to direct DB reader
                    start_time = time.time()
                    result = None
                    try:
                        from backend.services.studio.icap_mcp_client import icap_mcp_client
                        from backend.adapters.base import QueryResult as _QR
                        mcp_result = await icap_mcp_client.execute_sql(workflow.sql_query)
                        result = _QR(
                            columns=mcp_result["columns"],
                            rows=mcp_result["rows"],
                            row_count=mcp_result["row_count"],
                            execution_time_ms=int((time.time() - start_time) * 1000),
                        )
                        logger.info(f"Query executed via icap-postgres-mcp — {result.row_count} rows")
                    except Exception as mcp_err:
                        logger.warning(f"icap-postgres-mcp execution failed, falling back to direct DB: {mcp_err}")
                        await db_reader.connect()
                        result = await db_reader.execute_query(workflow.sql_query)
                    execution_time = int((time.time() - start_time) * 1000)

                    # Statistical + rule-based analysis (no LLM)
                    analysis_results = await self._perform_comprehensive_analysis(
                        result, workflow.metadata
                    )

                    # Risk scoring (no LLM)
                    risk_score = self._calculate_risk_score(analysis_results)

                    # Convert rows to JSON-serializable types (Decimal, UUID, datetime…)
                    rows_safe = self._make_json_safe_rows(result.rows)

                    # Remove non-user-friendly columns (raw UUIDs, JSONB blobs, internal IDs)
                    display_cols, display_rows = self._strip_non_user_friendly_columns(
                        result.columns, rows_safe, context.schema_metadata
                    )

                    # Use shared AgentServices (9 services shared by all 3 builders)
                    from backend.services.studio.agent_services import agent_services as _svc
                    _agent_ctx = {
                        "user_input": str(
                            workflow.intent.get("original_request")
                            or workflow.intent.get("objective")
                            or ""
                        ),
                        "engine_type": "analysis",
                        "intent_objective": str(workflow.intent.get("objective", "")),
                    }
                    _prompts = (workflow.metadata or {}).get("prompts", {})
                    _chart_prefs = (workflow.metadata or {}).get("visualization", {}).get(
                        "chart_preferences", []
                    )

                    # AI insights via shared InsightGeneratorService
                    insights = await _svc.insight_generator.generate_insights(
                        columns=display_cols,
                        rows=display_rows,
                        row_count=result.row_count,
                        agent_context=_agent_ctx,
                        custom_prompt=_prompts.get("insight_prompt"),
                    )

                    # AI result summary via shared SummaryGeneratorService
                    summary = await _svc.summary_generator.generate_summary(
                        columns=display_cols,
                        rows=display_rows,
                        row_count=result.row_count,
                        agent_context=_agent_ctx,
                        custom_prompt=_prompts.get("summary_prompt"),
                    )

                    # Chart data via shared VisualChartGeneratorService
                    chart_data = _svc.chart_generator.build_chart_data(
                        chart_preferences=_chart_prefs,
                        columns=display_cols,
                        rows=display_rows,
                    )

                    # Legacy chart suggestions for backward compat
                    try:
                        planner = get_visualization_planner()
                        chart_suggestions = planner.suggest_visualizations(
                            data=display_rows,
                            columns=display_cols,
                            intent=workflow.intent,
                        )
                    except Exception:
                        chart_suggestions = _chart_prefs

                    return AgentExecutionResult(
                        success=True,
                        workflow=workflow,
                        data={
                            "query_results": {
                                "columns": display_cols,
                                "rows": display_rows,
                                "row_count": result.row_count,
                            },
                            "analysis": analysis_results,
                            "insights": insights,
                            "risk_score": risk_score,
                            "charts": chart_data,
                            "chart_suggestions": chart_suggestions,
                            "execution_time_ms": execution_time,
                            "summary": summary,
                            "row_count": result.row_count,
                        },
                        execution_log={
                            "steps": [
                                "Connected to database",
                                f"Executed query in {execution_time}ms",
                                f"Retrieved {result.row_count} rows",
                                f"Applied {len(workflow.metadata.get('rules', []))} analysis rules",
                                f"Generated {len(insights)} insights",
                                f"Built {len(chart_data)} charts",
                            ],
                            "retry_count": retry_count,
                            "sql": workflow.sql_query,
                        },
                    )

                finally:
                    await db_reader.disconnect()

            except Exception as e:
                last_error = str(e)
                retry_count += 1
                logger.warning(f"Analysis execution attempt {retry_count} failed: {e}")

                error_category = self._categorize_error(str(e))

                if retry_count <= self.max_retries:
                    if error_category == "syntax":
                        logger.info(f"Attempting LLM SQL correction (retry {retry_count})...")
                        # Prefer context.schema_metadata (has column types) over matched_schema (names only)
                        schema_for_correction = context.schema_metadata or workflow.metadata.get("matched_schema", {})
                        schema_summary = self._create_schema_summary(schema_for_correction)
                        # Build extra_context from error clues
                        extra_context = ""
                        error_str = str(e)

                        # If the error is specifically about date format, try both common formats.
                        # Only skip to the next retry if we actually modified the SQL; otherwise
                        # fall through to the generic LLM-based fixer so we don't get stuck
                        # retrying the same broken query.
                        if "date/time field value out of range" in error_str.lower() or "invalid input syntax for type" in error_str.lower():
                            date_fix_applied = False
                            # Try with YYYY-MM-DD format first (more common)
                            date_formats = ['YYYY-MM-DD', 'MM/DD/YYYY']
                            for date_format in date_formats:
                                fixed_sql = original_sql.replace(
                                    "TO_TIMESTAMP(column->>'value', 'MM/DD/YYYY')",
                                    f"TO_TIMESTAMP(column->>'value', '{date_format}')"
                                )
                                fixed_sql = fixed_sql.replace(
                                    "TO_TIMESTAMP(icap_invoice.invoice_date->>'value', 'MM/DD/YYYY')",
                                    f"TO_TIMESTAMP(icap_invoice.invoice_date->>'value', '{date_format}')"
                                )
                                fixed_sql = fixed_sql.replace(
                                    "TO_TIMESTAMP(icap_invoice.due_date->>'value', 'MM/DD/YYYY')",
                                    f"TO_TIMESTAMP(icap_invoice.due_date->>'value', '{date_format}')"
                                )
                                
                                # Test if this fixes the issue
                                if fixed_sql != original_sql:
                                    logger.info(f"Trying date format: {date_format}")
                                    workflow.sql_query = fixed_sql
                                    date_fix_applied = True
                                    break
                            
                            # If we applied a concrete date-format fix, retry with the updated SQL.
                            # If not, continue into the generic LLM correction path below.
                            if date_fix_applied:
                                continue

                        # If the database complains about empty-string timestamps, give the LLM
                        # an explicit hint to treat "" as NULL before casting.
                        if 'invalid input syntax for type timestamp: ""' in error_str.lower():
                            extra_context += (
                                "\nIMPORTANT — The error shows an empty string being cast to a timestamp "
                                '(invalid input syntax for type timestamp: ""). '
                                "When fixing the SQL, ensure that any timestamp casts safely handle empty "
                                "strings by using patterns like NULLIF(column, '')::timestamp or by "
                                "filtering out column = '' before casting. Do NOT cast empty strings "
                                "directly to timestamp.\n"
                            )

                        # Detect nested JSONB structure from the error message
                        jsonb_key_hint = self._detect_jsonb_nested_key(error_str)
                        if jsonb_key_hint:
                            extra_context += (
                                f"\nIMPORTANT — The JSONB column stores a complex object. "
                                f"The actual value is under the key '{jsonb_key_hint}'. "
                                f"Use column->>'{ jsonb_key_hint }' to extract it. "
                                f"For dates: TO_TIMESTAMP(column->>'{ jsonb_key_hint }', 'YYYY-MM-DD') "
                                f"or (column->>'{ jsonb_key_hint }')::timestamp. "
                                f"For numbers: (column->>'{ jsonb_key_hint }')::numeric. "
                                f"Replace ALL #>> '{{}}' casts in the SQL with ->>'{ jsonb_key_hint }' casts.\n"
                            )
                            logger.info(f"Detected JSONB nested key: '{jsonb_key_hint}'")

                        # For enum errors, fetch the actual valid values from the DB
                        if "enum" in error_str.lower():
                            import re as _re
                            m = _re.search(r'for enum (\w+)', error_str)
                            if m:
                                enum_name = m.group(1)
                                try:
                                    db_cfg = get_decrypted_db_config(context.db_config)
                                    enum_values = await self._get_enum_values_from_db(enum_name, db_cfg)
                                    if enum_values:
                                        extra_context += (
                                            f"\nIMPORTANT — Valid values for enum '{enum_name}': "
                                            f"{enum_values}\nYou MUST use one of these exact values.\n"
                                        )
                                        logger.info(f"Fetched enum values for {enum_name}: {enum_values}")
                                except Exception as enum_e:
                                    logger.warning(f"Could not fetch enum values: {enum_e}")
                        db_type = get_decrypted_db_config(context.db_config).get("type", "postgresql").lower()
                        fixed_sql = await self._fix_analysis_sql_with_llm(
                            original_sql=original_sql,
                            error_message=error_str,
                            schema_summary=schema_summary,
                            intent=workflow.intent,
                            extra_context=extra_context,
                            db_type=db_type,
                        )
                        if fixed_sql != workflow.sql_query:
                            workflow.sql_query = fixed_sql
                            logger.info("SQL updated with LLM correction")
                        else:
                            logger.warning("LLM correction returned same SQL — stopping retries")
                            break

                    elif error_category == "permission":
                        logger.error("Permission error — not retrying")
                        break

                    backoff_time = 2 ** retry_count if error_category in ("connection", "timeout") else 1
                    logger.info(f"Retrying in {backoff_time}s...")
                    await self._async_sleep(backoff_time)

        logger.error(f"Analysis agent execution failed after {retry_count} attempts")
        return AgentExecutionResult(
            success=False,
            workflow=workflow,
            error=f"Execution failed after {retry_count} retries: {last_error}",
            execution_log={
                "steps": [f"Retry {i + 1}: Failed" for i in range(retry_count)],
                "retry_count": retry_count,
                "final_error": last_error,
            },
        )

    # =========================================================
    # CREATE PIPELINE — LLM STEPS (independent implementations)
    # =========================================================

    async def _extract_analysis_intent(
        self,
        user_input: str,
        schema_metadata: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Step 1: Extract analysis intent with confidence scoring and ambiguity detection.
        """
        filtered_schema = self._filter_relevant_tables(user_input, schema_metadata)
        schema_summary = self._create_schema_summary(filtered_schema)

        prompt = f"""
You are a data analysis expert. Extract the analysis intent from the user's request.

User Request: "{user_input}"

Available Schema (filtered to relevant tables):
{schema_summary}

Provide a JSON response with:
1. objective: Clear description of what analysis to perform
2. analysis_type: One of (threshold_monitoring, anomaly_detection, trend_analysis, data_quality, comparative, general)
3. metrics: List of metric column names to analyze
4. entities: List of tables/columns involved
5. conditions: Any filtering conditions (e.g. date ranges, status filters)
6. time_range: Any time-based filtering
7. confidence: Float 0-1 — how clearly defined the request is
8. ambiguities: List of unclear aspects (empty list if clear)

Response (JSON only):
"""

        response = await self._call_openai(prompt, temperature=0.3)
        try:
            intent = json.loads(self._strip_json_fences(response))
        except (json.JSONDecodeError, ValueError):
            logger.warning(f"Intent JSON parse failed, using fallback. Raw: {response[:200]}")
            intent = {
                "objective": user_input,
                "analysis_type": "general",
                "metrics": [],
                "entities": [],
                "conditions": [],
                "time_range": None,
                "confidence": 0.5,
                "ambiguities": ["Could not parse intent from user input"],
            }

        logger.debug(f"Extracted analysis intent: {intent}")
        return intent

    async def _match_analysis_schema(
        self,
        intent: Dict[str, Any],
        schema_metadata: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Step 2: Match analysis entities and metrics to actual DB schema columns.
        """
        schema_summary = self._create_schema_summary(schema_metadata)

        prompt = f"""
Match the analysis intent to the actual database schema.

Intent:
{json.dumps(intent, indent=2)}

Available Schema:
{schema_summary}

CRITICAL RULES — read carefully before generating joins:
- Only use tables and columns that are EXPLICITLY listed in the Available Schema above.
- For JOIN conditions, only use columns that are visible in the schema as foreign keys (marked FK or ↳ Relationships) or as clearly matching primary keys between tables.
- Do NOT invent, guess, or assume join columns (e.g., tenant_id, customer_id, workspace_id) if they are not shown in the schema summary above.
- If two tables have no visible FK relationship in the schema, do NOT join them. Query only the table that has the required data.
- When in doubt, omit a join rather than invent a column.

Provide JSON with:
1. tables: List of tables to use, each with relevant columns (only real columns from schema)
2. metric_columns: Actual column names to use for the metrics (only real columns)
3. joins: Required join conditions (ONLY using columns explicitly shown in schema above)
4. filters: Column-level filter conditions
5. time_column: Column to use for time-series (if applicable, else null)

Response (JSON only):
"""

        response = await self._call_openai(prompt, temperature=0.2)
        try:
            matched = json.loads(self._strip_json_fences(response))
        except (json.JSONDecodeError, ValueError):
            logger.warning("Schema match JSON parse failed, using empty schema")
            matched = {"views": [], "metric_columns": [], "joins": [], "filters": [], "time_column": None}

        logger.debug(f"Matched analysis schema: {matched}")
        return matched

    async def _generate_analysis_sql(
        self,
        intent: Dict[str, Any],
        matched_schema: Dict[str, Any],
        schema_metadata: Optional[Dict[str, Any]] = None,
        db_type: str = "postgresql",
    ) -> str:
        """
        Step 3: Generate optimized SQL for data extraction.
        Uses actual column types from schema_metadata so LLM generates correct casts
        for special types (JSONB, custom enums, etc.) from the start.
        """
        type_hints = self._build_column_type_hints(matched_schema, schema_metadata or {}, db_type)
        prompt = f"""
Generate a {db_type.upper()} SQL query to extract data for analysis.

Analysis Intent:
{json.dumps(intent, indent=2)}

Matched Schema:
{json.dumps(matched_schema, indent=2)}
{type_hints}
Requirements:
1. Include all metric columns needed for analysis
2. Include time column if time_column is specified (for trend analysis)
3. Use appropriate JOINs from matched_schema.joins — ONLY on columns explicitly listed there
4. Apply only the filters from matched_schema.filters — do NOT invent extra WHERE conditions
5. DO NOT add LIMIT (added automatically at execution)
6. Order by time column if present, else by primary key
7. Use table aliases for readability
8. Apply type casts shown in "Column Type Notes" above (if any)
9. CRITICAL: Do NOT invent or assume join columns. If a join condition uses a column not listed in the schema, remove that join entirely and restructure the query to only use tables you can actually join on real columns.

Return ONLY the SQL query with no explanation, no markdown, no JSON:
"""

        sql = await self._call_openai_sql(prompt)
        sql = self._extract_sql_from_response(sql)
        logger.debug(f"Generated analysis SQL: {sql[:200]}")
        return sql

    async def _validate_analysis_sql(
        self,
        sql: str,
        db_config: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Step 4a: Validate SQL — static guard → EXPLAIN → 5-row preview.
        """
        result = {
            "valid": True,
            "errors": [],
            "warnings": [],
            "preview_data": None,
            "estimated_rows": 0,
        }

        if not sql or not sql.strip():
            result["valid"] = False
            result["errors"].append("Empty SQL generated")
            return result

        try:
            if not db_config:
                logger.debug("No DB config — skipping live SQL validation")
                return result

            db_config_dict = get_decrypted_db_config(db_config)
            db_reader = await self._create_db_reader(db_config_dict)

            try:
                await db_reader.connect()

                # EXPLAIN for row estimate
                try:
                    explain_result = await db_reader.explain_query(sql)
                    result["estimated_rows"] = self._extract_row_estimate(explain_result)
                except Exception as explain_err:
                    logger.warning(f"EXPLAIN failed: {explain_err}")

                # 5-row preview
                preview = await db_reader.execute_query(sql, limit=5)
                result["preview_data"] = {
                    "columns": preview.columns,
                    "rows": preview.rows[:5],
                }

            finally:
                await db_reader.disconnect()

        except Exception as e:
            result["valid"] = False
            result["errors"].append(str(e))
            logger.error(f"Analysis SQL validation failed: {e}")

        return result

    async def _regenerate_analysis_sql_with_feedback(
        self,
        intent: Dict[str, Any],
        matched_schema: Dict[str, Any],
        errors: List[str],
        schema_metadata: Optional[Dict[str, Any]] = None,
        db_type: str = "postgresql",
    ) -> str:
        """
        Step 4b: Regenerate SQL incorporating validation error feedback.
        """
        import re as _re
        type_hints = self._build_column_type_hints(matched_schema, schema_metadata or {}, db_type)

        # Extract non-existent columns from error messages to explicitly prohibit them
        nonexistent_cols: list[str] = []
        for err in errors:
            m = _re.search(r'column [\w."]*?(\w+)["\s]* does not exist', err, _re.IGNORECASE)
            if m:
                nonexistent_cols.append(m.group(1))

        col_prohibition = ""
        if nonexistent_cols:
            cols_list = ", ".join(f"`{c}`" for c in set(nonexistent_cols))
            col_prohibition = (
                f"\nCRITICAL — the following columns DO NOT EXIST in the database: {cols_list}. "
                f"Do NOT use these columns anywhere in the query. "
                f"Remove any JOINs, WHERE clauses, or SELECT expressions that reference them. "
                f"If a table cannot be joined without a non-existent column, drop that table from the query entirely.\n"
            )

        prompt = f"""
The previous {db_type.upper()} SQL query for data analysis had errors. Generate a corrected version.

Analysis Intent:
{json.dumps(intent, indent=2)}

Matched Schema:
{json.dumps(matched_schema, indent=2)}
{type_hints}{col_prohibition}
Errors from previous attempt:
{json.dumps(errors, indent=2)}

IMPORTANT: Fix ONLY the errors listed above. Do NOT add WHERE conditions or filters not in the original intent.
Apply column type casts from "Column Type Notes" (if any).
Only JOIN tables using columns that are explicitly listed in the Matched Schema above.

Return ONLY the corrected SQL query, no explanation, no markdown, no JSON:
"""

        sql = await self._call_openai_sql(prompt)
        return self._extract_sql_from_response(sql)

    async def _define_analysis_rules(
        self,
        intent: Dict[str, Any],
        matched_schema: Dict[str, Any],
    ) -> List[Dict[str, Any]]:
        """
        Step 5: Define analysis rules via LLM based on intent and schema.
        """
        prompt = f"""
Define analysis rules for monitoring and threshold checks.

Analysis Intent:
{json.dumps(intent, indent=2)}

Available Metric Columns:
{json.dumps(matched_schema.get('metric_columns', []), indent=2)}

Generate 3-6 analysis rules as a JSON array. Each rule must have:
- name: Descriptive rule name
- type: One of (threshold, null_check, duplicate_check, range_check, pattern_check)
- column: Column name to check
- condition: One of (greater_than, less_than, equals, not_null, is_duplicate, in_range)
- threshold: Numeric threshold (for threshold/range rules) or null
- severity: One of (critical, warning, info)

Response (JSON array only):
"""

        response = await self._call_openai(prompt, temperature=0.3)
        try:
            rules = json.loads(self._strip_json_fences(response))
            if not isinstance(rules, list):
                rules = []
        except (json.JSONDecodeError, ValueError):
            logger.warning("Rules JSON parse failed, using empty rules list")
            rules = []

        logger.debug(f"Defined {len(rules)} analysis rules")
        return rules

    async def _generate_analysis_explanation(
        self,
        intent: Dict[str, Any],
        rules: List[Dict[str, Any]],
        preview_data: Optional[Dict[str, Any]],
    ) -> str:
        """
        Step 6: Generate natural-language explanation of what this analysis agent does.
        """
        preview_context = ""
        if preview_data and preview_data.get("rows"):
            preview_context = f"\nSample data preview ({len(preview_data['rows'])} rows): columns = {preview_data['columns']}"

        prompt = f"""
Explain this data analysis agent to a business user in 2-3 sentences.

Analysis Goal: {intent.get('objective')}
Analysis Type: {intent.get('analysis_type')}
Rules Count: {len(rules)}
{preview_context}

Describe:
1. What data it monitors
2. What it checks for (thresholds, anomalies, trends)
3. What insights it will surface
"""

        explanation = await self._call_openai(prompt, temperature=0.5)
        return explanation.strip()

    async def _suggest_analysis_charts(
        self,
        intent: Dict[str, Any],
        preview_data: Optional[Dict[str, Any]],
    ) -> List[Dict[str, Any]]:
        """
        Step 7: Suggest appropriate chart types using the Visualization Planner.
        """
        if not preview_data or not preview_data.get("rows"):
            return [{"type": "table", "title": "Analysis Results", "priority": 1}]

        try:
            planner = get_visualization_planner()
            return planner.suggest_visualizations(
                data=preview_data["rows"],
                columns=preview_data["columns"],
                intent=intent,
            )
        except Exception as e:
            logger.error(f"Chart suggestion failed: {e}")
            return [{"type": "table", "title": "Analysis Results", "priority": 1}]

    # =========================================================
    # EXECUTE PIPELINE — LLM STEPS
    # =========================================================

    async def _generate_insights(
        self,
        intent: Dict[str, Any],
        result: QueryResult,
        analysis: Dict[str, Any],
    ) -> List[str]:
        """
        Generate AI-powered narrative insights from analysis results.
        """
        try:
            prompt = f"""
Based on this data analysis, generate 3-5 key business insights.

Analysis Goal: {intent.get('objective')}
Analysis Type: {intent.get('analysis_type')}

Data Summary:
- Total Rows: {result.row_count}
- Rule Violations: {sum(1 for r in analysis.get('rule_results', []) if not r.get('passed'))}
- Anomalies Detected: {len(analysis.get('anomalies', []))}
- Data Quality Score: {analysis.get('data_quality', {}).get('score', 100)}
- Trends Found: {len(analysis.get('trends', []))}

Statistics:
{json.dumps(analysis.get('statistics', {}), indent=2)}

Respond with a JSON array of insight strings only:
"""
            response = await self._call_openai(prompt, temperature=0.5)
            insights = json.loads(self._strip_json_fences(response))
            return insights if isinstance(insights, list) else [response]
        except Exception:
            return self._generate_fallback_insights(analysis)

    async def _generate_result_summary(
        self,
        intent: Dict[str, Any],
        result: QueryResult,
        insights: List[str],
    ) -> str:
        """
        Generate an executive summary of the analysis execution results.
        """
        prompt = f"""
Summarize these analysis results for a business stakeholder in 1-2 sentences.

Analysis Goal: {intent.get('objective')}
Rows Analyzed: {result.row_count}
Top Insights: {insights[:3]}

Provide a brief executive summary:
"""

        try:
            summary = await self._call_openai(prompt, temperature=0.5)
            return summary.strip()
        except Exception:
            return f"Analysis completed. {result.row_count} rows analyzed. {'; '.join(insights[:2])}"

    @staticmethod
    def _detect_jsonb_nested_key(error_message: str) -> Optional[str]:
        """
        When PostgreSQL shows: invalid input syntax for type X: '{"value": "...", ...}'
        the error embeds the actual JSONB content that failed to cast.
        Parse it to find which key holds the actual scalar value.

        Returns the key name (e.g. 'value') or None if not detectable.
        Works for any database that stores document-extraction style JSONB objects.
        """
        import re as _re, json as _json
        # PostgreSQL error format: invalid input syntax for type X: "{ JSON }"
        m = _re.search(
            r'invalid input syntax for type [^:]+: "(\{.+\})"',
            error_message,
            _re.DOTALL,
        )
        if not m:
            return None
        try:
            obj = _json.loads(m.group(1))
            if not isinstance(obj, dict):
                return None
            # Prioritised list of keys commonly used in OCR/extraction systems
            for key in ("value", "val", "data", "text", "amount", "date", "content"):
                if key in obj and isinstance(obj[key], (str, int, float)):
                    return key
        except Exception:
            pass
        return None

    async def _get_enum_values_from_db(self, enum_name: str, db_config: Dict[str, Any]) -> List[str]:
        """Query the database for valid enum values. Only supported for PostgreSQL."""
        import re as _re
        if not _re.match(r'^\w+$', enum_name):
            return []  # Safety: only allow valid identifiers

        db_type = db_config.get("type", "postgresql").lower()

        if db_type == "postgresql":
            try:
                import asyncpg
                conn = await asyncpg.connect(
                    host=db_config["host"],
                    port=db_config.get("port", 5432),
                    database=db_config["database"],
                    user=db_config["username"],
                    password=db_config["password"],
                    ssl=db_config.get("ssl_enabled", False),
                    timeout=10,
                )
                try:
                    rows = await conn.fetch(
                        f"SELECT unnest(enum_range(NULL::{enum_name}))::text AS v"
                    )
                    return [row['v'] for row in rows]
                finally:
                    await conn.close()
            except Exception as e:
                logger.warning(f"Could not fetch PostgreSQL enum values for {enum_name}: {e}")
                return []

        # MySQL, SQLite, etc. — enum values not discoverable via this method
        logger.info(f"Enum value lookup not supported for db_type={db_type}")
        return []
    
    async def _detect_date_format(self, db_config: Dict[str, Any], table_name: str, column_name: str) -> str:
        """
        Detect the date format used in a JSONB column by sampling data.
        Returns the appropriate date format string for TO_TIMESTAMP.
        """
        try:
            db_reader = await self._create_db_reader(db_config)
            await db_reader.connect()
            
            # Sample a few rows to detect date format
            sample_query = f"""
                SELECT {column_name}->>'value' as date_value
                FROM {table_name}
                WHERE {column_name} IS NOT NULL
                LIMIT 5
            """
            
            result = await db_reader.execute_query(sample_query)
            await db_reader.disconnect()
            
            if not result.rows:
                return 'YYYY-MM-DD'  # Default fallback
            
            # Analyze sample dates
            dates = [row.get('date_value') for row in result.rows if row.get('date_value')]
            if not dates:
                return 'YYYY-MM-DD'
            
            # Check common date formats
            for date_str in dates:
                if not date_str:
                    continue
                    
                # Try YYYY-MM-DD format (2026-01-29)
                if len(date_str) == 10 and date_str[4] == '-' and date_str[7] == '-':
                    try:
                        year, month, day = date_str.split('-')
                        if len(year) == 4 and len(month) == 2 and len(day) == 2:
                            int(year)
                            int(month)
                            int(day)
                            return 'YYYY-MM-DD'
                    except:
                        pass
                
                # Try MM/DD/YYYY format (01/29/2026)
                elif len(date_str) == 10 and date_str[2] == '/' and date_str[5] == '/':
                    try:
                        month, day, year = date_str.split('/')
                        if len(year) == 4 and len(month) == 2 and len(day) == 2:
                            int(year)
                            int(month)
                            int(day)
                            return 'MM/DD/YYYY'
                    except:
                        pass
            
            # Default to YYYY-MM-DD if no clear pattern
            return 'YYYY-MM-DD'
            
        except Exception as e:
            logger.warning(f"Failed to detect date format: {e}")
            return 'YYYY-MM-DD'

    async def _fix_analysis_sql_with_llm(
        self,
        original_sql: str,
        error_message: str,
        schema_summary: str,
        intent: Dict[str, Any],
        extra_context: str = "",
        db_type: str = "postgresql",
    ) -> str:
        """
        Use LLM to fix a failed SQL query based on the database error message.
        """
        # Build db-type-specific correction hints
        if db_type == "postgresql":
            db_specific_hints = """\
2. If the error shows a JSONB column holds a complex object like {"value": "...", "confidence": ...}:
   - The actual data is nested under a key (e.g. 'value'). Use column->>'value' to extract it.
   - For dates: TO_TIMESTAMP(column->>'value', 'YYYY-MM-DD') or (column->>'value')::timestamp
   - For numbers: (column->>'value')::numeric
   - Replace ALL #>> '{}' casts with ->>'value' casts if the JSONB contains a nested object.
   - If the JSONB is a simple scalar string, use (column #>> '{}')::timestamp or ::numeric
3. If the error mentions "invalid input value for enum" and valid enum values are listed above — use one of those exact values in the WHERE clause."""
        elif db_type == "mysql":
            db_specific_hints = """\
2. MySQL uses CAST(column AS DATETIME) or CAST(column AS DECIMAL) for type conversions.
3. MySQL enum errors: use the exact case-sensitive value from the enum definition."""
        else:
            db_specific_hints = "2. Use standard SQL type casting appropriate for this database."

        import re as _re_analysis_fix
        # Extract non-existent column from error like "column i.tenant_id does not exist"
        missing_col_hint = ""
        col_match = _re_analysis_fix.search(
            r'column [\w."]*?(\w+)["\s]* does not exist', error_message, _re_analysis_fix.IGNORECASE
        )
        if col_match:
            missing_col = col_match.group(1)
            missing_col_hint = (
                f"\nCRITICAL: The column `{missing_col}` does NOT exist in the database. "
                f"Do NOT use `{missing_col}` anywhere in the corrected query. "
                f"Remove any JOIN, WHERE, or SELECT that references `{missing_col}`. "
                f"If a table cannot be joined without this column, remove that table from the query. "
                f"Only use columns that are explicitly listed in the Available Schema below.\n"
            )

        prompt = f"""
The following {db_type.upper()} SQL failed. Fix the specific error and return corrected SQL.

Original SQL:
```sql
{original_sql}
```

Error Message:
{error_message}
{missing_col_hint}
Available Schema (with column types):
{schema_summary}
{extra_context}
Analysis Intent:
{json.dumps(intent, indent=2)}

Instructions:
1. Identify the specific error (wrong column, missing GROUP BY, wrong table name, type mismatch, etc.)
{db_specific_hints}
4. Fix ONLY the broken part — do NOT add, remove, or change WHERE clauses that were not in the original SQL
5. Do NOT add new filter conditions or status filters that were not in the original SQL
6. Only use columns and tables that are explicitly listed in the Available Schema above — do NOT invent column names
7. Only JOIN tables using actual FK relationships shown in the schema — do NOT invent join columns
8. Return ONLY the corrected SQL query — no explanation, no JSON, no markdown

Corrected SQL:
"""

        try:
            response = await self._call_openai_sql(prompt, temperature=0.2)
            logger.info(f"LLM SQL correction raw response (first 300 chars): {response[:300]!r}")
            fixed_sql = self._extract_sql_from_response(response.strip())
            # Fallback: if extraction still didn't produce SQL, find SELECT in raw response
            if not fixed_sql.strip().upper().startswith("SELECT"):
                upper = response.upper()
                idx = upper.find("SELECT")
                if idx != -1:
                    fixed_sql = response[idx:].strip()
                    # Trim trailing markdown fence if present
                    fence_idx = fixed_sql.find("```")
                    if fence_idx > 10:
                        fixed_sql = fixed_sql[:fence_idx].strip()
                    logger.info("Extracted SQL from LLM response via SELECT search fallback")
            return fixed_sql.strip()
        except Exception as e:
            logger.error(f"LLM SQL fix failed: {e}")
            return original_sql

    # =========================================================
    # STATISTICAL ANALYSIS METHODS (no LLM — analysis-specific)
    # =========================================================

    async def _perform_comprehensive_analysis(
        self,
        result: QueryResult,
        metadata: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Perform statistical analysis: rules, anomalies, statistics, quality, trends.
        """
        analysis: Dict[str, Any] = {
            "rule_results": [],
            "anomalies": [],
            "statistics": {},
            "data_quality": {},
            "trends": [],
        }

        for rule in metadata.get("rules", []):
            analysis["rule_results"].append(self._apply_rule(result, rule))

        anomaly_config = metadata.get("anomaly_config", {})
        if anomaly_config.get("enabled", True):
            analysis["anomalies"] = self._detect_anomalies(result, anomaly_config)

        analysis["statistics"] = self._calculate_statistics(result)
        analysis["data_quality"] = self._check_data_quality(result)
        analysis["trends"] = self._analyze_trends(result)

        return analysis

    def _apply_rule(self, result: QueryResult, rule: Dict[str, Any]) -> Dict[str, Any]:
        column = rule.get("column")
        condition = rule.get("condition")
        threshold = rule.get("threshold")
        violations = []
        
        # Convert rows to JSON-safe format to handle Decimal values
        safe_rows = self._make_json_safe_rows(result.rows)
        
        for row in safe_rows:
            value = row.get(column)
            if value is None:
                continue
            violated = (
                (condition == "greater_than" and value > threshold) or
                (condition == "less_than" and value < threshold) or
                (condition == "equals" and value == threshold) or
                (condition == "not_equals" and value != threshold)
            )
            if violated:
                violations.append({"row": row, "value": value, "threshold": threshold})

        return {
            "rule": rule.get("name", "Unnamed Rule"),
            "type": rule.get("type"),
            "violations_count": len(violations),
            "violations": violations[:10],
            "passed": len(violations) == 0,
        }

    def _detect_anomalies(self, result: QueryResult, config: Dict[str, Any]) -> List[Dict[str, Any]]:
        anomalies = []
        z_threshold = config.get("z_score_threshold", 3.0)

        if not result.rows:
            return anomalies

        # Convert rows to JSON-safe format to handle Decimal values
        safe_rows = self._make_json_safe_rows(result.rows)
        
        numeric_columns = [
            col for col in result.columns
            if isinstance(safe_rows[0].get(col), (int, float))
        ]

        for column in numeric_columns:
            values = [row.get(column) for row in safe_rows if row.get(column) is not None]
            if len(values) < 3:
                continue

            mean = statistics.mean(values)
            stdev = statistics.stdev(values) if len(values) > 1 else 0
            if stdev == 0:
                continue

            for i, row in enumerate(safe_rows):
                value = row.get(column)
                if value is None:
                    continue
                z_score = abs((value - mean) / stdev)
                if z_score > z_threshold:
                    anomalies.append({
                        "row_index": i,
                        "column": column,
                        "value": value,
                        "z_score": round(z_score, 2),
                        "mean": round(mean, 2),
                        "stdev": round(stdev, 2),
                        "severity": "high" if z_score > 4 else "medium",
                    })

        return anomalies

    def _calculate_statistics(self, result: QueryResult) -> Dict[str, Any]:
        stats: Dict[str, Any] = {"total_rows": result.row_count, "columns": {}}
        if not result.rows:
            return stats

        # Convert rows to JSON-safe format to handle Decimal values
        safe_rows = self._make_json_safe_rows(result.rows)
        
        for column in result.columns:
            values = [row.get(column) for row in safe_rows if row.get(column) is not None]
            col_stats: Dict[str, Any] = {
                "non_null_count": len(values),
                "null_count": result.row_count - len(values),
                "null_percentage": round((result.row_count - len(values)) / result.row_count * 100, 2),
            }
            if values and isinstance(values[0], (int, float)):
                col_stats.update({
                    "min": min(values),
                    "max": max(values),
                    "mean": round(statistics.mean(values), 2),
                    "median": round(statistics.median(values), 2),
                    "stdev": round(statistics.stdev(values), 2) if len(values) > 1 else 0,
                })
            elif values and isinstance(values[0], str):
                col_stats.update({
                    "unique_count": len(set(values)),
                    "most_common": max(set(values), key=values.count),
                })
            stats["columns"][column] = col_stats

        return stats

    def _check_data_quality(self, result: QueryResult) -> Dict[str, Any]:
        quality: Dict[str, Any] = {"issues": [], "score": 100.0}
        if not result.rows:
            return quality
        
        # Convert rows to JSON-safe format to handle Decimal values
        safe_rows = self._make_json_safe_rows(result.rows)
                
        for column in result.columns:
            null_count = sum(1 for row in safe_rows if row.get(column) is None)
            null_pct = (null_count / result.row_count) * 100
            if null_pct > 50:
                quality["issues"].append({
                    "type": "high_null_percentage",
                    "column": column,
                    "percentage": round(null_pct, 2),
                    "severity": "high",
                })
                quality["score"] -= 10
        
        for id_col in [col for col in result.columns if "id" in col.lower()] :
            values = [row.get(id_col) for row in safe_rows if row.get(id_col) is not None]
            if len(values) != len(set(str(v) for v in values)):
                quality["issues"].append({"type": "duplicate_ids", "column": id_col, "severity": "high"})
                quality["score"] -= 15
        
        quality["score"] = max(0.0, quality["score"])
        return quality

    def _analyze_trends(self, result: QueryResult) -> List[Dict[str, Any]]:
        trends = []
        if len(result.rows) < 3:
            return trends

        # Convert rows to JSON-safe format to handle Decimal values
        safe_rows = self._make_json_safe_rows(result.rows)
        
        date_columns = [
            col for col in result.columns
            if any(k in col.lower() for k in ("date", "time", "created", "updated"))
        ]
        if not date_columns:
            return trends

        numeric_columns = [
            col for col in result.columns
            if safe_rows and isinstance(safe_rows[0].get(col), (int, float))
        ]

        for num_col in numeric_columns:
            values = [row.get(num_col) for row in safe_rows if row.get(num_col) is not None]
            if len(values) < 3:
                continue
            first_half = statistics.mean(values[: len(values) // 2])
            second_half = statistics.mean(values[len(values) // 2:])
            change_pct = ((second_half - first_half) / first_half * 100) if first_half != 0 else 0
            if abs(change_pct) > 10:
                trends.append({
                    "column": num_col,
                    "direction": "increasing" if change_pct > 0 else "decreasing",
                    "change_percentage": round(change_pct, 2),
                    "significance": "high" if abs(change_pct) > 50 else "medium",
                })

        return trends

    def _calculate_risk_score(self, analysis: Dict[str, Any]) -> Dict[str, Any]:
        risk_score = 0.0
        risk_factors = []

        failed_rules = [r for r in analysis.get("rule_results", []) if not r.get("passed")]
        if failed_rules:
            risk_score += len(failed_rules) * 10
            risk_factors.append(f"{len(failed_rules)} rule violations")

        high_anomalies = [a for a in analysis.get("anomalies", []) if a.get("severity") == "high"]
        if high_anomalies:
            risk_score += len(high_anomalies) * 15
            risk_factors.append(f"{len(high_anomalies)} high-severity anomalies")

        quality_score = analysis.get("data_quality", {}).get("score", 100)
        if quality_score < 70:
            risk_score += (100 - quality_score) / 2
            risk_factors.append("Low data quality")

        risk_score = min(100.0, risk_score)
        return {
            "score": round(risk_score, 2),
            "level": "high" if risk_score > 70 else "medium" if risk_score > 30 else "low",
            "factors": risk_factors,
        }

    def _generate_fallback_insights(self, analysis: Dict[str, Any]) -> List[str]:
        """Rule-based fallback when LLM insight generation fails."""
        insights = []
        failed_rules = [r for r in analysis.get("rule_results", []) if not r.get("passed")]
        if failed_rules:
            insights.append(f"Found {len(failed_rules)} rule violations requiring attention")
        anomalies = analysis.get("anomalies", [])
        if anomalies:
            insights.append(f"Detected {len(anomalies)} statistical anomalies in the data")
        quality_score = analysis.get("data_quality", {}).get("score", 100)
        if quality_score < 80:
            insights.append(f"Data quality score is {quality_score}% — consider data cleanup")
        for trend in analysis.get("trends", [])[:2]:
            insights.append(
                f"{trend['column']} is {trend['direction']} by {trend['change_percentage']}%"
            )
        return insights or ["No significant insights detected"]

    # =========================================================
    # UTILITY METHODS
    # =========================================================

    def _categorize_error(self, error_message: str) -> str:
        error_lower = error_message.lower()
        if any(k in error_lower for k in ("syntax error", "invalid syntax", "column", "does not exist",
                                           "ambiguous", "unknown column", "must appear in the group by",
                                           "invalid input value for enum", "operator does not exist",
                                           "function", "type", "cannot cast", "jsonb")):
            return "syntax"
        if any(k in error_lower for k in ("timeout", "timed out")):
            return "timeout"
        if any(k in error_lower for k in ("connection refused", "could not connect", "connection lost")):
            return "connection"
        if any(k in error_lower for k in ("permission denied", "access denied", "insufficient privileges")):
            return "permission"
        return "other"

    def _extract_row_estimate(self, explain_result: Dict[str, Any]) -> int:
        if isinstance(explain_result, dict) and "Plan" in explain_result:
            return int(explain_result["Plan"].get("Plan Rows", 0))
        return 0

    async def _create_db_reader(self, db_config: Dict[str, Any]):
        db_type = db_config.get("type", "postgresql").lower()
        missing = [k for k in ("host", "database", "username", "password") if not db_config.get(k)]
        if missing:
            raise ValueError(
                f"Workspace database not configured (missing: {', '.join(missing)}). "
                "Please add your database credentials in Developer → Database Connection."
            )
        config = DBReaderConfig(
            host=db_config["host"],
            port=db_config.get("port", 5432 if db_type == "postgresql" else 3306),
            database=db_config["database"],
            username=db_config["username"],
            password=db_config["password"],
            ssl_enabled=db_config.get("ssl_enabled", False),
            timeout_seconds=db_config.get("timeout_seconds", 30),
        )
        if db_type == "postgresql":
            return PostgresReader(config)
        elif db_type == "mysql":
            return MySQLReader(config)
        raise ValueError(f"Unsupported database type: {db_type}")

    @staticmethod
    def _strip_json_fences(text: str) -> str:
        """Remove markdown code fences (```json...``` or ```...```) from LLM output."""
        text = text.strip()
        if text.startswith("```"):
            text = text[3:]
            if text.startswith("json"):
                text = text[4:]
            if text.endswith("```"):
                text = text[:-3]
        return text.strip()

    @staticmethod
    def _extract_sql_from_response(raw: str) -> str:
        """
        Robustly extract plain SQL from LLM response that may be:
        - Raw SQL
        - Wrapped in ```sql ... ``` or ``` ... ``` fences
        - Wrapped in ```json ... ``` fences with json body
        - A JSON object like {"sql_query": "SELECT..."} or {"query": "SELECT..."}
        """
        sql = raw.strip()
        # Strip markdown fences
        if sql.startswith("```sql"):
            sql = sql[6:]
        elif sql.startswith("```"):
            sql = sql[3:]
        if sql.endswith("```"):
            sql = sql[:-3]
        sql = sql.strip()
        # If LLM used ```json fence, strip the "json" word prefix
        if sql.lower().startswith("json") and "\n" in sql:
            sql = sql[sql.index("\n"):].strip()
        # If still looks like a JSON object, try to extract SQL from common keys
        if sql.startswith("{"):
            try:
                import json as _json
                obj = _json.loads(sql)
                for key in ("sql_query", "sql", "query", "SQL", "corrected_sql", "fixed_sql", "result"):
                    if key in obj and isinstance(obj[key], str):
                        sql = obj[key].strip()
                        break
            except Exception:
                pass
        return sql

    async def _call_openai(self, prompt: str, temperature: float = 0.3) -> str:
        """Call OpenAI API for JSON-response tasks (intent, schema matching, rules, charts)."""
        try:
            client = get_openai_client()
            response = await client.chat.completions.create(
                model=settings.openai_model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a data analysis expert. Always respond with valid JSON when asked.",
                    },
                    {"role": "user", "content": prompt},
                ],
                temperature=temperature,
                max_tokens=2000,
            )
            return response.choices[0].message.content or ""
        except Exception as e:
            logger.error(f"OpenAI API call failed: {e}")
            raise

    async def _call_openai_sql(self, prompt: str, temperature: float = 0.1) -> str:
        """Call OpenAI API for SQL generation/correction tasks.
        Uses a SQL-specific system prompt that does NOT force JSON output,
        preventing the LLM from wrapping SQL in a JSON object.
        """
        try:
            client = get_openai_client()
            response = await client.chat.completions.create(
                model=settings.openai_model,
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are a SQL expert. Return ONLY the SQL query — "
                            "no explanations, no JSON, no markdown code fences."
                        ),
                    },
                    {"role": "user", "content": prompt},
                ],
                temperature=temperature,
                max_tokens=2000,
            )
            return response.choices[0].message.content or ""
        except Exception as e:
            logger.error(f"OpenAI SQL API call failed: {e}")
            raise

    def _build_column_type_hints(
        self,
        matched_schema: Dict[str, Any],
        schema_metadata: Dict[str, Any],
        db_type: str,
    ) -> str:
        """
        Build a 'Column Type Notes' section for SQL generation prompts - VIEWS ONLY (NOT TABLES).

        Reads actual column types from schema_metadata and generates db-specific
        casting instructions for special types (JSONB, custom enums, MySQL JSON, etc.).
        Returns an empty string if no special handling is needed, so prompts stay clean.
        """
        if not schema_metadata or not matched_schema:
            return ""

        views_in_schema = schema_metadata.get("views", {})
        if not views_in_schema or isinstance(views_in_schema, list):
            return ""

        # Collect view names mentioned in matched_schema
        raw_views = matched_schema.get("views", [])
        if not raw_views:
            return ""

        # matched_schema views can be list of strings, dicts, or mixed
        view_names: List[str] = []
        for v in raw_views:
            if isinstance(v, dict):
                name = v.get("view_name") or v.get("view") or v.get("name", "")
            else:
                name = str(v)
            if name:
                view_names.append(name)

        # Standard types that need no special handling
        _STANDARD_TYPES = {
            "integer", "bigint", "smallint", "int", "int2", "int4", "int8",
            "numeric", "decimal", "real", "float", "double precision", "float4", "float8",
            "character varying", "varchar", "text", "char", "character",
            "boolean", "bool",
            "date",
            "timestamp", "timestamp without time zone", "timestamp with time zone",
            "timestamptz",
            "uuid", "bytea", "interval", "xml", "array",
            "tinyint", "mediumint",           # MySQL
            "datetime", "longtext", "mediumtext", "tinytext",  # MySQL
        }

        notes: List[str] = []
        for view_name in view_names:
            view_info = views_in_schema.get(view_name)
            if not view_info:
                continue
            columns = view_info.get("columns", {})
            if not isinstance(columns, dict):
                continue
        
            for col_name, col_info in columns.items():
                col_type = ""
                if isinstance(col_info, dict):
                    col_type = col_info.get("type", "").lower().strip()
                elif isinstance(col_info, str):
                    col_type = col_info.lower().strip()
        
                if not col_type or col_type in _STANDARD_TYPES:
                    continue
        
                # PostgreSQL JSONB / JSON
                if db_type == "postgresql" and col_type in ("jsonb", "json"):
                    notes.append(
                        f"  - {view_name}.{col_name} ({col_type.upper()}): "
                        f"This column may store a simple scalar OR a complex object like "
                        f'{{"value": "...", "confidence": ...}}. '
                        f"If it stores a complex object: use {col_name}->>'value' to extract the scalar. "
                        f"For timestamps: TO_TIMESTAMP({col_name}->>'value', 'YYYY-MM-DD') or ({col_name}->>'value')::timestamp. "
                        f"For numerics: ({col_name}->>'value')::numeric. "
                        f"If it stores a simple scalar: use ({col_name} #>> '{{}}')::timestamp or ::numeric."
                    )
        
                # MySQL JSON
                elif db_type == "mysql" and col_type == "json":
                    notes.append(
                        f"  - {view_name}.{col_name} (JSON): "
                        f"cast to text with JSON_UNQUOTE(JSON_EXTRACT({col_name}, '$')), "
                        f"to decimal with CAST({col_name}->>'$' AS DECIMAL)"
                    )
        
                # PostgreSQL user-defined enum or other custom type
                elif db_type == "postgresql":
                    notes.append(
                        f"  - {view_name}.{col_name} (custom type: '{col_type}'): "
                        f"use exact case-sensitive enum values in WHERE clauses; "
                        f"cast to text with {col_name}::text if needed"
                    )

        if not notes:
            return ""

        return (
            "\n\nColumn Type Notes — apply these casts in the generated SQL:\n"
            + "\n".join(notes)
            + "\n"
        )

    def _filter_relevant_tables(
        self,
        user_input: str,
        schema_metadata: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Filter schema to only include VIEWS relevant to the user's request.
        Tables are never used — agents strictly query views from the configured DB."""
        if not schema_metadata or not isinstance(schema_metadata, dict):
            return schema_metadata or {}

        views = schema_metadata.get("views", {})
        if not views:
            logger.warning("No views found in schema_metadata — agent has no schema to work with")
            return {"views": {}}

        user_lower = user_input.lower()
        keywords: set = set()

        keyword_patterns = {
            "invoice": ["invoice", "bill", "billing", "payment"],
            "customer": ["customer", "client", "buyer", "account"],
            "product": ["product", "item", "goods", "merchandise", "sku"],
            "order": ["order", "purchase", "transaction", "sale"],
            "payment": ["payment", "paid", "pay"],
            "user": ["user", "employee", "staff", "person"],
            "inventory": ["inventory", "stock", "warehouse"],
            "shipping": ["shipping", "delivery", "shipment"],
            "vendor": ["vendor", "supplier", "provider"],
            "revenue": ["revenue", "sales", "income", "earnings"],
            "expense": ["expense", "cost", "spending"],
            "location": ["location", "site", "branch", "place"],
            "document": ["document", "doc", "file", "record"],
            "gl": ["gl", "general ledger", "account", "ledger"],
            "tenant": ["tenant", "workspace", "organisation", "organization"],
        }

        for base_kw, variations in keyword_patterns.items():
            for variation in variations:
                if variation in user_lower:
                    keywords.add(base_kw)
                    keywords.update(variations)

        # No keywords → return all views (safe fallback)
        if not keywords:
            return {"views": views, "_user_relationships": schema_metadata.get("_user_relationships", [])}

        view_scores: Dict[str, int] = {}
        for view_name, view_info in views.items():
            score = 0
            for kw in keywords:
                if kw in view_name.lower():
                    score += 10
            columns = view_info.get("columns", {})
            for col_name in columns.keys():
                for kw in keywords:
                    if kw in col_name.lower():
                        score += 2
            if score > 0:
                view_scores[view_name] = score

        # No match → return all views (safe fallback)
        if not view_scores:
            return {"views": views, "_user_relationships": schema_metadata.get("_user_relationships", [])}

        top_views = [name for name, _ in sorted(view_scores.items(), key=lambda x: x[1], reverse=True)[:10]]
        filtered_views = {name: views[name] for name in top_views if name in views}

        logger.info(f"Filtered to {len(filtered_views)}/{len(views)} views for keywords: {keywords}")
        return {
            "views": filtered_views,
            "_user_relationships": schema_metadata.get("_user_relationships", []),
        }

    def _create_schema_summary(self, schema_metadata: Dict[str, Any]) -> str:
        """Compact schema summary for LLM prompts (reduces token usage)."""
        if not schema_metadata or not isinstance(schema_metadata, dict):
            return "No schema available"
        views = schema_metadata.get("views", {})
        
        # VIEWS ONLY (NOT TABLES) - Strict view-only access
        all_entities = {}
        all_entities.update(views)  # Views only - no tables
        
        if not all_entities:
            return "No views available"

        # matched_schema stores tables as a list of {table_name, columns}; handle both formats
        if isinstance(all_entities, list):
            lines = []
            for t in all_entities:
                if isinstance(t, dict) and "table_name" in t:
                    cols = t.get("columns", [])
                    if isinstance(cols, list):
                        col_str = ", ".join(str(c) for c in cols[:15])
                        if len(cols) > 15:
                            col_str += f" ... +{len(cols) - 15} more"
                    elif isinstance(cols, dict):
                        col_str = ", ".join(list(cols.keys())[:15])
                    else:
                        col_str = str(cols)
                    lines.append(f"• {t['table_name']}: {col_str}")
            return "\n".join(lines) if lines else "No views or tables available"

        lines = []
        for entity_name, entity_info in all_entities.items():
            columns = entity_info.get("columns", {})
            col_parts = []
            fk_info = []

            for col_name, col_info in list(columns.items())[:15]:
                if isinstance(col_info, dict):
                    col_type = (
                        col_info.get("type", "unknown")
                        .replace("character varying", "varchar")
                        .replace("timestamp without time zone", "timestamp")
                    )
                    if col_info.get("primary_key"):
                        col_parts.append(f"{col_name}({col_type},PK)")
                    elif col_info.get("foreign_key"):
                        fk = col_info["foreign_key"]
                        fk_info.append(f"{col_name}→{fk.get('references_table','?')}.{fk.get('references_column','?')}")
                        col_parts.append(f"{col_name}({col_type},FK)")
                    elif col_info.get("nullable", True):
                        col_parts.append(f"{col_name}({col_type},null)")
                    else:
                        col_parts.append(f"{col_name}({col_type})")
                else:
                    col_parts.append(f"{col_name}(unknown)")

            summary = f"• {entity_name}: {', '.join(col_parts)}"
            if len(columns) > 15:
                summary += f" ... +{len(columns) - 15} more"
            if fk_info:
                summary += f"\n  ↳ Relationships: {', '.join(fk_info)}"

            # Include user-defined relationships for this entity
            user_rels = schema_metadata.get("_user_relationships", [])
            user_rel_strs = [
                f"{r['from_column']}→{r['to_table']}.{r['to_column']}"
                for r in user_rels
                if r.get("from_table") == entity_name
            ]
            if user_rel_strs:
                summary += f"\n  ↳ User-defined FK: {', '.join(user_rel_strs)}"

            lines.append(summary)

        header = "NOTE: Only database VIEWS are available — never reference raw tables directly.\n"
        return header + "\n".join(lines)

    async def _async_sleep(self, seconds: float) -> None:
        import asyncio
        await asyncio.sleep(seconds)

    def _build_chart_data(
        self,
        chart_preferences: List[Dict[str, Any]],
        columns: List[str],
        rows: List[List],
    ) -> List[Dict[str, Any]]:
        """
        Transform query result rows into Recharts-compatible chart data.
        Uses chart_preferences from rich workflow metadata.
        """
        if not rows or not columns:
            return []
        row_dicts = [dict(zip(columns, row)) for row in rows]
        row_dicts = self._make_json_safe_rows([row_dicts])[0] if row_dicts else []
        chart_data: List[Dict[str, Any]] = []
        for pref in chart_preferences[:3]:
            chart_type = pref.get("type", "bar")
            if chart_type == "pie":
                data_key = pref.get("data_key")
                name_key = pref.get("name_key")
                if data_key and data_key in columns and name_key and name_key in columns:
                    data = [
                        {"name": str(r.get(name_key, "")), "value": r.get(data_key, 0)}
                        for r in row_dicts if r.get(data_key) is not None
                    ]
                else:
                    data = row_dicts[:10]
            else:
                x_key = pref.get("x_key")
                y_keys = pref.get("y_keys", [])
                if x_key and x_key in columns:
                    data = [
                        {x_key: str(r.get(x_key, "")),
                         **{yk: r.get(yk, 0) for yk in y_keys if yk in columns}}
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
    def _make_json_safe_rows(rows: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Ensure all row values are JSON-serializable.
        Handles: Decimal, UUID, datetime/date/time, bytes, nested dicts/lists.
        """
        import uuid as _uuid
        from datetime import datetime as _dt, date as _date, time as _time

        def convert(value: Any) -> Any:
            if value is None:
                return None
            if isinstance(value, bool):
                return value
            if isinstance(value, Decimal):
                return float(value)
            if isinstance(value, _uuid.UUID):
                return str(value)
            if isinstance(value, (_dt, _date, _time)):
                return value.isoformat()
            if isinstance(value, bytes):
                return value.hex()
            if isinstance(value, dict):
                return {k: convert(v) for k, v in value.items()}
            if isinstance(value, list):
                return [convert(v) for v in value]
            if isinstance(value, (int, float, str)):
                return value
            # Fallback: stringify anything else
            return str(value)

        return [
            {key: convert(val) for key, val in row.items()}
            for row in rows
        ]

    @staticmethod
    def _strip_non_user_friendly_columns(
        columns: List[str],
        rows: List[Dict[str, Any]],
        schema_metadata: Dict[str, Any],
    ):
        """
        Remove UUID/JSONB/internal-ID columns that are not useful to business users.
        Returns (kept_columns, filtered_rows). Always keeps at least one column.
        """
        import re as _re

        _UUID_RE = _re.compile(
            r'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$',
            _re.IGNORECASE,
        )
        _NON_FRIENDLY_TYPES = {"uuid", "jsonb", "json", "bytea"}
        _INTERNAL_PATTERNS = [
            r'^id$', r'_id$', r'^tenant_', r'^workspace_',
            r'^created_by$', r'^updated_by$', r'^deleted_by$',
            r'^deleted_at$', r'^is_deleted$',
        ]

        def _is_internal_name(name: str) -> bool:
            n = name.lower()
            return any(_re.search(p, n) for p in _INTERNAL_PATTERNS)

        schema_types: Dict[str, str] = {}
        for view_info in schema_metadata.get("views", {}).values():
            if not isinstance(view_info, dict):
                continue
            for col_name, col_info in view_info.get("columns", {}).items():
                if isinstance(col_info, dict):
                    schema_types[col_name] = col_info.get("type", "").lower()
                elif isinstance(col_info, str):
                    schema_types[col_name] = col_info.lower()

        sample = rows[0] if rows else {}
        skip: set = set()

        for col in columns:
            col_type = schema_types.get(col, "")
            val = sample.get(col)
            if col_type in _NON_FRIENDLY_TYPES:
                skip.add(col)
            elif isinstance(val, dict):
                skip.add(col)
            elif isinstance(val, str) and _UUID_RE.match(val) and _is_internal_name(col):
                skip.add(col)

        kept = [c for c in columns if c not in skip] or list(columns)
        filtered_rows = [{c: row.get(c) for c in kept} for row in rows]
        if skip:
            logger.debug(f"Stripped non-user-friendly columns: {sorted(skip)}")
        return kept, filtered_rows


# Alias for import compatibility
AnalysisAgent = AnalysisAgentEngine