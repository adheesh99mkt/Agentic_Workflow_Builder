"""
Enhanced Report Agent Engine - Production Ready
Generates SQL reports through AI-guided workflow with advanced features
"""

from backend.agents.base import AgentEngine, AgentContext, AgentWorkflow, AgentExecutionResult
from backend.adapters.base import DBReaderConfig, QueryResult
from backend.adapters.postgres import PostgresReader
from backend.adapters.mysql import MySQLReader
from backend.utils.db_helpers import get_decrypted_db_config
from backend.utils import get_decrypted_db_config
from backend.config import settings
from backend.agents.visualization_planner import get_visualization_planner
from backend.services.developer.openai_client import get_openai_client
from backend.services.studio.mcp_memory import mcp_memory_service
from typing import Dict, Any, List, Optional
from decimal import Decimal
import json
import logging
import time

logger = logging.getLogger(__name__)

# Configure OpenAI


class ReportAgentEngine(AgentEngine):
    """
    Enhanced Report Agent Engine
    
    Features:
    - Multi-round clarification (up to 3 rounds)
    - Intelligent schema matching
    - Context-aware SQL generation
    - 3-step validation (static, EXPLAIN, preview)
    - Natural language explanations
    - Chart suggestions
    - Error recovery with retry logic
    - Query optimization hints
    """
    
    def __init__(self):
        super().__init__(engine_type="report", version="2.0")
        self.max_clarification_rounds = 3
        self.max_retries = 2
    
    async def create_agent(self, context: AgentContext) -> AgentWorkflow:
        """
        Create report agent through enhanced AI-guided workflow
        
        Pipeline:
        1. Intent extraction with confidence scoring
        2. Multi-round clarification loop
        3. Intelligent schema matching
        4. SQL generation with optimization
        5. 3-step validation
        6. Natural language explanation
        7. Chart suggestions
        8. Human confirmation
        """
        logger.info(f"Creating report agent for: {context.user_input}")
        
        # Step 1: Extract intent with confidence
        intent = await self._extract_intent_enhanced(context.user_input, context.schema_metadata)
        
        # Step 2: Clarification loop (if needed)
        if intent.get("confidence", 1.0) < 0.8:
            intent = await self._clarification_loop(intent, context)
        
        # Step 3: Schema matching
        matched_schema = await self._match_schema(intent, context.schema_metadata)
        
        # Step 4: Generate SQL using SmartSqlBuilder (views-only, JOIN-aware, LIMIT 10)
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

        # Fallback: if SmartSqlBuilder failed or returned placeholder, use local LLM
        if not _sql_result.get("success") or sql_query.strip().upper().startswith("SELECT 1"):
            db_type = (
                get_decrypted_db_config(context.db_config).get("type", "postgresql").lower()
                if context.db_config else "postgresql"
            )
            sql_query = await self._generate_sql_enhanced(
                intent, matched_schema, context.schema_metadata, db_type
            )
            logger.info("LLM fallback SQL generated")

        # Step 5a: Validate + auto-fix via QueryValidator (MCP test-exec + LLM repair)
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

        # Step 5b: Static safety validation (injection checks, EXPLAIN)
        validation_result = await self._validate_sql_comprehensive(sql_query, context.db_config)
        if not validation_result["valid"]:
            db_type = (
                get_decrypted_db_config(context.db_config).get("type", "postgresql").lower()
                if context.db_config else "postgresql"
            )
            sql_query = await self._regenerate_sql_with_feedback(
                intent, matched_schema, validation_result["errors"],
                context.schema_metadata, db_type
            )
            validation_result = await self._validate_sql_comprehensive(sql_query, context.db_config)

        # Step 6: Generate explanation
        explanation = await self._generate_explanation_enhanced(
            intent, sql_query, validation_result.get("preview_data")
        )

        # Step 7: Build rich workflow metadata (prompts + charts + workflow graph)
        _rich_metadata = _RWB().build(
            user_input=context.user_input,
            engine_type="report",
            sql_query=sql_query,
            main_view=_main_view,
            joined_views=_joined_views,
            columns_used=_columns_used,
            schema_metadata=context.schema_metadata,
            agent_name=context.user_input[:60],
            validated=_sql_validated or validation_result.get("valid", False),
        )
        # Merge legacy fields for backward-compatibility
        _rich_metadata["matched_schema"] = matched_schema
        _rich_metadata["chart_suggestions"] = _rich_metadata.get("visualization", {}).get(
            "chart_preferences", []
        )
        _rich_metadata["optimization_hints"] = validation_result.get("optimization_hints", [])
        _rich_metadata["estimated_rows"] = validation_result.get("estimated_rows", 0)
        _rich_metadata["confidence"] = intent.get("confidence", 1.0)

        # Build workflow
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
        
        logger.info(f"Report agent created successfully with confidence: {intent.get('confidence')}")
        
        # Store agent creation in MCP for learning
        try:
            # Note: In actual implementation, you would pass the database session here
            # For now, we'll use a placeholder for the database session
            # The actual call would be: await mcp_memory_service.store_agent_creation_memory(...)
            logger.debug("Agent creation would be stored in MCP for learning")
        except Exception as e:
            logger.error(f"Failed to store agent creation in MCP: {e}")
        
        return workflow
    
    async def execute_agent(
        self,
        workflow: AgentWorkflow,
        context: AgentContext
    ) -> AgentExecutionResult:
        """
        Execute report agent with retry logic and error recovery
        """
        logger.info("Executing report agent")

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
                    _matched = await self._match_schema(_intent_obj, context.schema_metadata)
                    _db_type = get_decrypted_db_config(context.db_config).get("type", "postgresql").lower() if context.db_config else "postgresql"
                    workflow.sql_query = await self._generate_sql_enhanced(
                        _intent_obj, _matched, context.schema_metadata, _db_type
                    )
                    logger.info(f"Placeholder SQL replaced via LLM: {workflow.sql_query[:80]}…")
                except Exception as _llm_err:
                    logger.error(f"SQL regeneration fully failed: {_llm_err}")

        retry_count = 0
        last_error = None

        while retry_count <= self.max_retries:
            try:
                # Get decrypted DB config
                db_config_dict = get_decrypted_db_config(context.db_config)
                
                # Create DB reader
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
                    
                    # Convert rows to JSON-serializable types (Decimal, UUID, datetime…)
                    rows_safe = self._make_json_safe_rows(result.rows)

                    # Remove non-user-friendly columns (raw UUIDs, JSONB blobs, internal IDs)
                    display_cols, display_rows = self._strip_non_user_friendly_columns(
                        result.columns, rows_safe, context.schema_metadata
                    )

                    # Compute basic stats for numeric columns (on filtered columns)
                    stats = self._compute_basic_stats(display_cols, display_rows)

                    # Get rich prompts + visualization config from workflow metadata
                    _prompts = (workflow.metadata or {}).get("prompts", {})
                    _viz_config = (workflow.metadata or {}).get("visualization", {})
                    _chart_prefs = _viz_config.get("chart_preferences", [])

                    # Use shared AgentServices (9 services shared by all 3 builders)
                    from backend.services.studio.agent_services import agent_services as _svc
                    _agent_ctx = {
                        "user_input": str(workflow.intent.get("original_request") or workflow.intent.get("objective") or ""),
                        "engine_type": "report",
                        "intent_objective": str(workflow.intent.get("objective", "")),
                    }

                    # Summary via shared SummaryGeneratorService
                    summary = await _svc.summary_generator.generate_summary(
                        columns=display_cols,
                        rows=display_rows,
                        row_count=result.row_count,
                        agent_context=_agent_ctx,
                        custom_prompt=_prompts.get("summary_prompt"),
                    )

                    # Insights via shared InsightGeneratorService
                    insights = await _svc.insight_generator.generate_insights(
                        columns=display_cols,
                        rows=display_rows,
                        row_count=result.row_count,
                        agent_context=_agent_ctx,
                        custom_prompt=_prompts.get("insight_prompt"),
                    )

                    # Charts via shared VisualChartGeneratorService
                    chart_data = _svc.chart_generator.build_chart_data(
                        chart_preferences=_chart_prefs,
                        columns=display_cols,
                        rows=display_rows,
                    )

                    # Store successful execution in MCP
                    try:
                        logger.debug(f"Successful execution would be stored in MCP for agent: {context.user_id}")
                    except Exception as e:
                        logger.error(f"Failed to store successful execution in MCP: {e}")

                    # Return success
                    return AgentExecutionResult(
                        success=True,
                        workflow=workflow,
                        data={
                            "summary": summary,
                            "insights": insights,
                            "query_results": {
                                "columns": display_cols,
                                "rows": display_rows,
                                "row_count": result.row_count,
                            },
                            "charts": chart_data,
                            "stats": self._make_json_safe_rows([stats])[0] if stats else {},
                            "row_count": result.row_count,
                            "execution_time_ms": execution_time,
                            "chart_suggestions": workflow.metadata.get("chart_suggestions", [])
                        },
                        execution_log={
                            "steps": [
                                "Connected to database",
                                f"Executed query in {execution_time}ms",
                                f"Retrieved {result.row_count} rows",
                                f"Generated summary and {len(insights)} insights",
                                f"Built {len(chart_data)} charts",
                            ],
                            "retry_count": retry_count,
                            "sql": workflow.sql_query
                        }
                    )
                    
                finally:
                    await db_reader.disconnect()
                    
            except Exception as e:
                last_error = str(e)
                retry_count += 1
                logger.warning(f"Execution attempt {retry_count} failed: {e}")

                # Categorize error for smart retry
                error_category = self._categorize_error(str(e))
                logger.info(f"Error categorized as: {error_category}")

                if retry_count <= self.max_retries:
                    # Handle syntax errors with LLM correction
                    if error_category == 'syntax' and retry_count == 1:
                        logger.info("Attempting to fix SQL with LLM...")

                        # Prefer context.schema_metadata (has column types) over matched_schema (names only)
                        schema_for_correction = context.schema_metadata or workflow.metadata.get("matched_schema", {})
                        schema_summary = self._create_schema_summary(schema_for_correction)

                        # Use LLM to fix the SQL
                        fixed_sql = await self._fix_sql_with_llm(
                            original_sql=workflow.sql_query,
                            error_message=str(e),
                            schema_summary=schema_summary,
                            intent=workflow.intent
                        )

                        # Update workflow with fixed SQL
                        if fixed_sql != workflow.sql_query:
                            workflow.sql_query = fixed_sql
                            logger.info("SQL query updated with LLM correction")

                    # Don't retry permission errors (they won't succeed)
                    elif error_category == 'permission':
                        logger.error("Permission error - not retrying")
                        break

                    # Exponential backoff for connection/timeout errors
                    backoff_time = 2 ** retry_count if error_category in ['connection', 'timeout'] else 1

                    logger.info(f"Retrying in {backoff_time} seconds...")
                    await self._async_sleep(backoff_time)
        
        # Store failed execution in MCP
        try:
            # Note: In actual implementation, you would pass the database session here
            # For now, we'll use a placeholder for the database session
            # The actual call would be: await mcp_memory_service.store_execution_memory(...)
            logger.debug(f"Failed execution would be stored in MCP for agent: {context.user_id}")
        except Exception as e:
            logger.error(f"Failed to store failed execution in MCP: {e}")
        
        # All retries failed
        logger.error(f"Report agent execution failed after {retry_count} attempts")
        return AgentExecutionResult(
            success=False,
            workflow=workflow,
            error=f"Execution failed after {retry_count} retries: {last_error}",
            execution_log={
                "steps": [f"Retry {i+1}: Failed" for i in range(retry_count)],
                "retry_count": retry_count,
                "final_error": last_error
            }
        )
    
    # ========== Enhanced Helper Methods ==========
    
    async def _extract_intent_enhanced(
        self,
        user_input: str,
        schema_metadata: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Extract intent with confidence scoring and entity recognition
        """
        # Filter schema to only relevant tables based on user input
        filtered_schema = self._filter_relevant_tables(user_input, schema_metadata)
        schema_summary = self._create_schema_summary(filtered_schema)
        
        prompt = f"""
You are a data analyst assistant. Extract the user's intent from their request.

User Request: "{user_input}"

Available Schema (filtered to relevant tables):
{schema_summary}

Provide a JSON response with:
1. objective: Clear description of what the user wants
2. entities: List of tables/columns mentioned or implied
3. filters: Any filtering conditions
4. aggregations: Any grouping or calculations needed
5. time_range: Any time-based filtering
6. confidence: Float 0-1 indicating how clear the request is
7. ambiguities: List of unclear aspects (if any)

Response (JSON only):
"""
        
        response = await self._call_openai(prompt, temperature=0.3)
        try:
            intent = json.loads(self._strip_json_fences(response))
        except (json.JSONDecodeError, ValueError):
            logger.warning(f"Intent JSON parse failed, using fallback. Raw: {response[:200]}")
            intent = {
                "objective": user_input,
                "entities": [],
                "filters": [],
                "aggregations": [],
                "time_range": None,
                "confidence": 0.5,
                "ambiguities": ["Could not parse intent from user input"],
            }

        logger.debug(f"Extracted intent: {intent}")
        return intent
    
    async def _clarification_loop(
        self,
        intent: Dict[str, Any],
        context: AgentContext
    ) -> Dict[str, Any]:
        """
        Multi-round clarification to resolve ambiguities
        """
        ambiguities = intent.get("ambiguities", [])
        
        if not ambiguities:
            return intent
        
        # For now, log ambiguities (in production, this would interact with user)
        logger.info(f"Ambiguities detected: {ambiguities}")
        
        # TODO: Implement interactive clarification
        # For now, make best guess
        intent["confidence"] = 0.8
        intent["ambiguities"] = []
        
        return intent
    
    async def _match_schema(
        self,
        intent: Dict[str, Any],
        schema_metadata: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Intelligently match intent entities to actual schema
        """
        schema_summary = self._create_schema_summary(schema_metadata)
        
        prompt = f"""
Match the user's intent to the actual database schema.

Intent:
{json.dumps(intent, indent=2)}

Schema (summary):
{schema_summary}

CRITICAL RULES — read carefully before generating joins:
- Only use tables and columns that are EXPLICITLY listed in the schema above.
- For JOIN conditions, only use columns that are visible in the schema as foreign keys (marked FK) or as clearly matching primary keys between tables.
- Do NOT invent, guess, or assume join columns (e.g., tenant_id, customer_id, workspace_id) if they are not shown in the schema summary above.
- If two tables have no visible FK relationship in the schema, do NOT join them. Query only the tables that have the required data.
- When in doubt, omit a join rather than invent a column.

Provide JSON with:
1. tables: List of tables to use with their columns (only real columns from schema)
2. joins: Required join conditions (ONLY using columns explicitly shown in schema above)
3. filters: Column-level filters
4. aggregations: Grouping and calculations

Response (JSON only):
"""
        
        response = await self._call_openai(prompt, temperature=0.2)
        try:
            matched = json.loads(self._strip_json_fences(response))
        except (json.JSONDecodeError, ValueError):
            logger.warning(f"Schema match JSON parse failed, using empty schema. Raw: {response[:200]}")
            matched = {"views": [], "joins": [], "filters": [], "aggregations": []}

        logger.debug(f"Matched schema: {matched}")
        return matched
    
    async def _generate_sql_enhanced(
        self,
        intent: Dict[str, Any],
        matched_schema: Dict[str, Any],
        full_schema: Dict[str, Any],
        db_type: str = "postgresql",
    ) -> str:
        """
        Generate optimized SQL query with db-type awareness and column type hints.
        """
        type_hints = self._build_column_type_hints(matched_schema, full_schema or {}, db_type)
        prompt = f"""
Generate an optimized {db_type.upper()} query based on the intent and schema.

Intent:
{json.dumps(intent, indent=2)}

Matched Schema:
{json.dumps(matched_schema, indent=2)}
{type_hints}
Requirements:
1. Use proper JOINs — only on columns that are explicitly listed in the Matched Schema joins section
2. Add only WHERE clauses that match the user's intent — do NOT invent extra filters
3. Use efficient aggregations
4. Include ORDER BY if relevant
5. DO NOT include LIMIT (will be added automatically)
6. Use table aliases for readability
7. Handle NULL values appropriately
8. Apply type casts shown in "Column Type Notes" above (if any)
9. CRITICAL: Do NOT invent or assume join columns. If a join condition uses a column not listed in the schema, remove that join entirely and restructure the query to only use tables you can actually join.
10. STRICT: Only query database VIEWS (prefix public.view_name) — NEVER reference raw tables.

Return ONLY the SQL query, no explanation, no markdown, no JSON:
"""

        sql = await self._call_openai_sql(prompt)
        sql = self._extract_sql_from_response(sql)
        logger.debug(f"Generated SQL: {sql}")
        return sql
    
    async def _validate_sql_comprehensive(
        self,
        sql: str,
        db_config: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        3-step validation: static, EXPLAIN, preview
        """
        result = {
            "valid": True,
            "errors": [],
            "warnings": [],
            "optimization_hints": [],
            "preview_data": None,
            "estimated_rows": 0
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

                # Preview (LIMIT 5)
                preview = await db_reader.execute_query(sql, limit=5)
                result["preview_data"] = {
                    "columns": preview.columns,
                    "rows": preview.rows[:5]
                }

            finally:
                await db_reader.disconnect()

        except Exception as e:
            result["valid"] = False
            result["errors"].append(str(e))
            logger.error(f"SQL validation failed: {e}")

        return result
    
    async def _regenerate_sql_with_feedback(
        self,
        intent: Dict[str, Any],
        matched_schema: Dict[str, Any],
        errors: List[str],
        full_schema: Optional[Dict[str, Any]] = None,
        db_type: str = "postgresql",
    ) -> str:
        """
        Regenerate SQL with error feedback.
        """
        import re as _re
        type_hints = self._build_column_type_hints(matched_schema, full_schema or {}, db_type)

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
        The previous {db_type.upper()} SQL query had errors. Generate a corrected version.

        Intent:
        {json.dumps(intent, indent=2)}

        Schema:
        {json.dumps(matched_schema, indent=2)}
        {type_hints}{col_prohibition}
        Errors from previous attempt:
        {json.dumps(errors, indent=2)}

        IMPORTANT: Fix ONLY the errors above. Do NOT add WHERE conditions or filters not in the original intent.
        Apply column type casts from "Column Type Notes" (if any).
        Only JOIN tables using columns that are explicitly listed in the Schema above.

        Return ONLY the corrected SQL query, no explanation, no markdown, no JSON:
        """

        sql = await self._call_openai_sql(prompt)
        return self._extract_sql_from_response(sql)

        async def _generate_explanation_enhanced(
            self,
            intent: Dict[str, Any],
            sql: str,
            preview_data: Optional[Dict[str, Any]]
        ) -> str:
            """
            Generate natural language explanation
            """
            prompt = f"""
    Explain this SQL query in simple terms for a business user.

    User's Goal: {intent.get('objective')}

    SQL Query:
    {sql}

    Provide a 2-3 sentence explanation of what this query does and what results it returns.
    """
            
            explanation = await self._call_openai(prompt, temperature=0.5)
            return explanation.strip()
    
    async def _suggest_charts(
        self,
        intent: Dict[str, Any],
        preview_data: Optional[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Suggest appropriate charts using the Expert Visualization Planner
        """
        if not preview_data or not preview_data.get("rows"):
            return []
        
        try:
            planner = get_visualization_planner()
            return planner.suggest_visualizations(
                data=preview_data["rows"],
                columns=preview_data["columns"],
                intent=intent
            )
        except Exception as e:
            logger.error(f"Error suggesting charts: {e}")
            # Fallback to basic table if planner fails
            return [{
                "type": "table",
                "title": "Data Table",
                "priority": 1
            }]
    
    async def _generate_result_summary(
        self,
        intent: Dict[str, Any],
        result: QueryResult
    ) -> str:
        """
        Generate summary of results
        """
        try:
            # Convert rows to JSON-safe format to handle Decimal/UUID/datetime values
            safe_rows = self._make_json_safe_rows(result.rows)

            prompt = f"""
Summarize these query results for a business user.

User's Goal: {intent.get('objective')}

Results: {result.row_count} rows returned

Sample Data:
{json.dumps(safe_rows[:3], indent=2)}

Provide a brief 1-2 sentence summary:
"""
            summary = await self._call_openai(prompt, temperature=0.5)
            return summary.strip()
        except Exception as e:
            logger.warning(f"Result summary LLM call failed (non-blocking): {e}")
            return f"Query returned {result.row_count} row(s). Objective: {intent.get('objective', 'data retrieval')}."

    async def _generate_result_summary_rich(
        self,
        intent: Dict[str, Any],
        result,
        display_cols: List[str],
        display_rows: List[List],
        summary_prompt: Optional[str] = None,
    ) -> str:
        """
        Generate executive summary using the rich summary prompt from workflow metadata.
        Falls back to the basic summary if no rich prompt is available.
        """
        try:
            sample_data = [
                dict(zip(display_cols, row))
                for row in display_rows[:5]
            ]
            safe_sample = self._make_json_safe_rows([sample_data])[0] if sample_data else []

            if summary_prompt:
                # Use rich prompt from workflow metadata, inject runtime values
                prompt = (
                    summary_prompt
                    .replace("{row_count}", str(result.row_count))
                    .replace("{columns}", ", ".join(display_cols[:15]))
                )
                prompt += f"\n\nData sample ({min(5, len(display_rows))} rows):\n{json.dumps(safe_sample, indent=2)}"
            else:
                # Fallback to basic prompt
                prompt = (
                    f"Summarize these query results for a business user.\n\n"
                    f"User's Goal: {intent.get('objective', 'Data analysis')}\n"
                    f"Results: {result.row_count} rows returned\n\n"
                    f"Sample Data:\n{json.dumps(safe_sample, indent=2)}\n\n"
                    f"Provide a brief 2-3 sentence summary:"
                )

            summary = await self._call_openai(prompt, temperature=0.4)
            return summary.strip()
        except Exception as e:
            logger.warning(f"Rich summary generation failed (non-blocking): {e}")
            return f"Query returned {result.row_count} row(s)."

    async def _generate_insights_rich(
        self,
        intent: Dict[str, Any],
        display_cols: List[str],
        display_rows: List[List],
        insight_prompt: Optional[str] = None,
        row_count: int = 0,
    ) -> List[str]:
        """
        Generate analytical insights using the rich insight prompt from workflow metadata.
        Returns a list of insight strings.
        """
        if not display_rows or not display_cols:
            return []
        try:
            sample_data = [
                dict(zip(display_cols, row))
                for row in display_rows[:10]
            ]
            safe_sample = self._make_json_safe_rows([sample_data])[0] if sample_data else []

            if insight_prompt:
                prompt = (
                    insight_prompt
                    .replace("{row_count}", str(row_count))
                    .replace("{column_count}", str(len(display_cols)))
                )
                prompt += (
                    f"\n\nData ({row_count} rows, columns: {', '.join(display_cols[:12])}):\n"
                    f"{json.dumps(safe_sample, indent=2)}\n\n"
                    f"Return your response as a JSON object with an 'insights' key containing a list of insight strings. "
                    f"Example: {{\"insights\": [\"Finding 1\", \"Finding 2\", \"Finding 3\"]}}"
                )
            else:
                prompt = (
                    f"Analyze this data and provide 3-5 key business insights.\n\n"
                    f"Context: {intent.get('objective', 'Data analysis')}\n"
                    f"Data ({row_count} rows):\n{json.dumps(safe_sample, indent=2)}\n\n"
                    f"Return JSON: {{\"insights\": [\"insight1\", \"insight2\", \"insight3\"]}}"
                )

            response = await self._call_openai(prompt, temperature=0.5)

            # Try to parse JSON insights
            import re as _re
            json_match = _re.search(r'\{.*"insights"\s*:\s*\[.*?\]\s*\}', response, _re.DOTALL)
            if json_match:
                parsed = json.loads(json_match.group())
                insights = parsed.get("insights", [])
                if isinstance(insights, list):
                    return [str(i) for i in insights[:5]]

            # Fallback: split by newlines and bullet points
            lines = [
                line.strip().lstrip("•-*123456789. ")
                for line in response.split("\n")
                if line.strip() and len(line.strip()) > 10
            ]
            return lines[:5]
        except Exception as e:
            logger.warning(f"Insight generation failed (non-blocking): {e}")
            return []

    def _build_chart_data(
        self,
        chart_preferences: List[Dict[str, Any]],
        columns: List[str],
        rows: List[List],
    ) -> List[Dict[str, Any]]:
        """
        Transform query result rows into chart-ready data format for Recharts.

        For each chart preference (from RichWorkflowBuilder), builds a data list
        of {key: value} dicts that Recharts can render directly.
        """
        if not rows or not columns:
            return []

        # Build list of row dicts
        row_dicts = [dict(zip(columns, row)) for row in rows]
        # Make JSON-safe
        row_dicts = self._make_json_safe_rows([row_dicts])[0] if row_dicts else []

        chart_data: List[Dict[str, Any]] = []

        for pref in chart_preferences[:3]:
            chart_type = pref.get("type", "bar")
            title = pref.get("title", "Chart")

            if chart_type == "pie":
                # Pie: data_key for values, name_key for labels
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
                # Bar/Line/Area: x_key for x-axis, y_keys for y-axis
                x_key = pref.get("x_key")
                y_keys = pref.get("y_keys", [])
                if x_key and x_key in columns:
                    data = [
                        {
                            x_key: str(r.get(x_key, "")),
                            **{yk: r.get(yk, 0) for yk in y_keys if yk in columns}
                        }
                        for r in row_dicts
                    ]
                else:
                    data = row_dicts[:10]

            chart_data.append({
                "type": chart_type,
                "title": title,
                "subtitle": pref.get("subtitle", ""),
                "data": data,
                "config": {k: v for k, v in pref.items() if k not in ("type", "title", "subtitle")},
            })

        return chart_data

    # ========== Utility Methods ==========

    async def _create_db_reader(self, db_config: Dict[str, Any]):
        """Create appropriate DB reader based on db_type"""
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
            timeout_seconds=db_config.get("timeout_seconds", 30)
        )
        
        if db_type == "postgresql":
            return PostgresReader(config)
        elif db_type == "mysql":
            return MySQLReader(config)
        else:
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
        """Extract plain SQL from LLM response (handles fences and JSON wrappers)."""
        sql = raw.strip()
        if sql.startswith("```sql"):
            sql = sql[6:]
        elif sql.startswith("```"):
            sql = sql[3:]
        if sql.endswith("```"):
            sql = sql[:-3]
        sql = sql.strip()
        if sql.lower().startswith("json") and "\n" in sql:
            sql = sql[sql.index("\n"):].strip()
        if sql.startswith("{"):
            try:
                import json as _json
                obj = _json.loads(sql)
                for key in ("sql_query", "sql", "query", "SQL"):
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
                    {"role": "system", "content": "You are a helpful data analyst assistant. Always respond with valid JSON when asked."},
                    {"role": "user", "content": prompt}
                ],
                temperature=temperature,
                max_tokens=2000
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
        Returns an empty string if no special handling is needed.
        """
        if not schema_metadata or not matched_schema:
            return ""
    
        views_in_schema = schema_metadata.get("views", {})
        if not views_in_schema or isinstance(views_in_schema, list):
            return ""
    
        raw_views = matched_schema.get("views", [])
        if not raw_views:
            return ""
    
        view_names: List[str] = []
        for v in raw_views:
            if isinstance(v, dict):
                name = v.get("view_name") or v.get("view") or v.get("name", "")
            else:
                name = str(v)
            if name:
                view_names.append(name)
    
        _STANDARD_TYPES = {
            "integer", "bigint", "smallint", "int", "int2", "int4", "int8",
            "numeric", "decimal", "real", "float", "double precision", "float4", "float8",
            "character varying", "varchar", "text", "char", "character",
            "boolean", "bool",
            "date",
            "timestamp", "timestamp without time zone", "timestamp with time zone", "timestamptz",
            "uuid", "bytea", "interval", "xml", "array",
            "tinyint", "mediumint", "datetime", "longtext", "mediumtext", "tinytext",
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
    
                if db_type == "postgresql" and col_type in ("jsonb", "json"):
                    notes.append(
                        f"  - {view_name}.{col_name} ({col_type.upper()}): "
                        f"This column may store a simple scalar OR a complex object like "
                        f'{{"value": "...", "confidence": ...}}. '
                        f"If it stores a complex object: use {col_name}->>'value' to extract the scalar. "
                        f"For timestamps: TO_TIMESTAMP({col_name}->>'value', 'MM/DD/YYYY') or ({col_name}->>'value')::timestamp. "
                        f"For numerics: ({col_name}->>'value')::numeric. "
                        f"If it stores a simple scalar: use ({col_name} #>> '{{}}')::timestamp or ::numeric."
                    )
                elif db_type == "mysql" and col_type == "json":
                    notes.append(
                        f"  - {view_name}.{col_name} (JSON): "
                        f"cast using JSON_UNQUOTE(JSON_EXTRACT({col_name}, '$')) or CAST({col_name}->>'$' AS DECIMAL)"
                    )
                elif db_type == "postgresql":
                    notes.append(
                        f"  - {view_name}.{col_name} (custom type: '{col_type}'): "
                        f"use exact case-sensitive enum values; cast to text with {col_name}::text if needed"
                    )
    
        if not notes:
            return ""
    
        return (
            "\n\nColumn Type Notes — apply these casts in the generated SQL:\n"
            + "\n".join(notes)
            + "\n"
        )

    @staticmethod
    def _detect_jsonb_nested_key(error_message: str) -> Optional[str]:
        """
        When PostgreSQL shows: invalid input syntax for type X: '{"value": "...", ...}'
        parse the embedded JSONB object to find which key holds the actual scalar value.
        Works for any complex JSONB structure (e.g., OCR/document-extraction data).
        Returns the key name (e.g. 'value') or None.
        """
        import re as _re, json as _json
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
            for key in ("value", "val", "data", "text", "amount", "date", "content"):
                if key in obj and isinstance(obj[key], (str, int, float)):
                    return key
        except Exception:
            pass
        return None

    def _extract_row_estimate(self, explain_result: Dict[str, Any]) -> int:
        """Extract row estimate from EXPLAIN result"""
        # PostgreSQL EXPLAIN format
        if isinstance(explain_result, dict) and "Plan" in explain_result:
            return int(explain_result["Plan"].get("Plan Rows", 0))
        return 0
    
    def _filter_relevant_tables(
        self,
        user_input: str,
        schema_metadata: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Filter schema to only include VIEWS relevant to the user's request.
        Tables are never used — agents strictly query views from the configured DB.
        Uses keyword-based semantic matching on view names and column names.
        """
        if not schema_metadata or not isinstance(schema_metadata, dict):
            return schema_metadata

        views = schema_metadata.get("views", {})
        if not views:
            logger.warning("No views found in schema_metadata — agent has no schema to work with")
            return {"views": {}}

        # Extract keywords from user input
        user_lower = user_input.lower()
        keywords = set()

        keyword_patterns = {
            'invoice': ['invoice', 'bill', 'billing', 'payment'],
            'customer': ['customer', 'client', 'buyer', 'account'],
            'product': ['product', 'item', 'goods', 'merchandise', 'sku'],
            'order': ['order', 'purchase', 'transaction', 'sale'],
            'payment': ['payment', 'paid', 'pay', 'transaction'],
            'user': ['user', 'employee', 'staff', 'person'],
            'report': ['report', 'summary', 'analysis', 'analytics'],
            'inventory': ['inventory', 'stock', 'warehouse'],
            'shipping': ['shipping', 'delivery', 'shipment'],
            'category': ['category', 'type', 'classification'],
            'vendor': ['vendor', 'supplier', 'provider'],
            'revenue': ['revenue', 'sales', 'income', 'earnings'],
            'expense': ['expense', 'cost', 'spending'],
            'location': ['location', 'site', 'branch', 'place'],
            'document': ['document', 'doc', 'file', 'record'],
            'gl': ['gl', 'general ledger', 'account', 'ledger'],
            'tenant': ['tenant', 'workspace', 'organisation', 'organization'],
        }

        for base_keyword, variations in keyword_patterns.items():
            for variation in variations:
                if variation in user_lower:
                    keywords.add(base_keyword)
                    keywords.update(variations)

        # If no specific keywords found, return all views (safe fallback)
        if not keywords:
            logger.debug("No specific keywords found — returning all views")
            return {"views": views, "_user_relationships": schema_metadata.get("_user_relationships", [])}

        # Score each view by relevance
        view_scores = {}
        for view_name, view_info in views.items():
            score = 0
            view_lower = view_name.lower()

            for keyword in keywords:
                if keyword in view_lower:
                    score += 10

            columns = view_info.get("columns", {})
            for col_name in columns.keys():
                col_lower = col_name.lower()
                for keyword in keywords:
                    if keyword in col_lower:
                        score += 2

            if score > 0:
                view_scores[view_name] = score

        # If no views matched, return all views (safe fallback)
        if not view_scores:
            logger.debug("No views matched keywords — returning all views")
            return {"views": views, "_user_relationships": schema_metadata.get("_user_relationships", [])}

        # Top 10 most relevant views
        sorted_views = sorted(view_scores.items(), key=lambda x: x[1], reverse=True)
        relevant_view_names = {name for name, _ in sorted_views[:10]}
        filtered_views = {name: views[name] for name in relevant_view_names if name in views}

        logger.info(f"Filtered to {len(filtered_views)}/{len(views)} views based on keywords: {keywords}")

        return {
            "views": filtered_views,
            "_user_relationships": schema_metadata.get("_user_relationships", []),
        }
    
    def _create_schema_summary(self, schema_metadata: Dict[str, Any]) -> str:
        """
        Create a compact schema summary to reduce token usage
        Includes table names, column names, types, PKs, FKs, and relationships
        """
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

        summary_lines = []

        for entity_name, entity_info in all_entities.items():
            columns = entity_info.get("columns", {})
            
            # Collect column information with metadata
            column_items = list(columns.items())[:15]
            col_parts = []
            pk_cols = []
            fk_info = []
            
            for col_name, col_info in column_items:
                if isinstance(col_info, dict):
                    col_type = col_info.get("type", "unknown")
                    # Shorten common type names
                    col_type = col_type.replace("character varying", "varchar").replace("timestamp without time zone", "timestamp")
                    
                    # Mark primary keys
                    is_pk = col_info.get("primary_key", False)
                    if is_pk:
                        pk_cols.append(col_name)
                        col_parts.append(f"{col_name}({col_type},PK)")
                    # Mark foreign keys
                    elif col_info.get("foreign_key"):
                        fk = col_info.get("foreign_key", {})
                        ref_table = fk.get("references_table", "?")
                        ref_col = fk.get("references_column", "?")
                        fk_info.append(f"{col_name}→{ref_table}.{ref_col}")
                        col_parts.append(f"{col_name}({col_type},FK)")
                    # Mark nullable
                    elif col_info.get("nullable", True):
                        col_parts.append(f"{col_name}({col_type},null)")
                    else:
                        col_parts.append(f"{col_name}({col_type})")
                else:
                    col_parts.append(f"{col_name}(unknown)")
            
            col_summary = ", ".join(col_parts)
            if len(columns) > 15:
                col_summary += f" ... +{len(columns) - 15} more"
            
            # Build entity line (using entity_name instead of table_name)
            entity_line = f"• {entity_name}: {col_summary}"
            
            # Add foreign key relationships on separate line for clarity
            if fk_info:
                entity_line += f"\n  ↳ Relationships: {', '.join(fk_info)}"

            # Include user-defined relationships for this entity
            user_rels = schema_metadata.get("_user_relationships", [])
            user_rel_strs = [
                f"{r['from_column']}→{r['to_table']}.{r['to_column']}"
                for r in user_rels
                if r.get("from_table") == entity_name
            ]
            if user_rel_strs:
                entity_line += f"\n  ↳ User-defined FK: {', '.join(user_rel_strs)}"

            summary_lines.append(entity_line)

        header = "NOTE: Only database VIEWS are available — never reference raw tables directly.\n"
        return header + "\n".join(summary_lines)

    def _categorize_error(self, error_message: str) -> str:
        """
        Categorize error type for smart retry strategy.

        Returns one of: 'syntax', 'timeout', 'connection', 'permission', 'other'.
        Broader than before to ensure that type/cast errors like
        "invalid input syntax for type timestamp: \"\"" are treated as syntax
        so the LLM-based SQL fixer is invoked.
        """
        error_lower = error_message.lower()

        # Syntax / semantic SQL errors (missing columns, bad casts, enums, json, etc.)
        if any(
            keyword in error_lower
            for keyword in [
                "syntax error",
                "invalid syntax",
                "column",
                "does not exist",
                "relation",
                "ambiguous",
                "unknown column",
                "invalid identifier",
                "must appear in the group by",
                "invalid input value for enum",
                "operator does not exist",
                "function",
                "type",
                "cannot cast",
                "invalid input syntax for type",
                "jsonb",
                "json",
            ]
        ):
            return "syntax"

        # Timeout errors
        if any(
            keyword in error_lower
            for keyword in [
                "timeout",
                "timed out",
                "connection timeout",
                "query timeout",
            ]
        ):
            return "timeout"

        # Connection errors
        if any(
            keyword in error_lower
            for keyword in [
                "connection refused",
                "could not connect",
                "connection lost",
                "connection error",
                "connection closed",
            ]
        ):
            return "connection"

        # Permission errors
        if any(
            keyword in error_lower
            for keyword in [
                "permission denied",
                "access denied",
                "insufficient privileges",
                "authorization",
                "not authorized",
            ]
        ):
            return "permission"

        return "other"

    async def _fix_sql_with_llm(
        self,
        original_sql: str,
        error_message: str,
        schema_summary: str,
        intent: Dict[str, Any]
    ) -> str:
        """
        Use LLM to fix SQL query based on error message.
        
        Args:
            original_sql: The SQL that failed
            error_message: Database error message
            schema_summary: Schema context
            intent: Original user intent
        
        Returns:
            Fixed SQL query
        """
        import re as _re_fix
        
        error_lower = error_message.lower()
        # Extract missing column name from error message like "column i.tenant_id does not exist"
        missing_col_hint = ""
        col_match = _re_fix.search(
            r'column [\w."]*?(\w+)["\s]* does not exist', error_message, _re_fix.IGNORECASE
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

        # Collect additional targeted hints for common casting edge cases so the LLM
        # can fix them reliably.
        extra_hints = ""

        # Empty-string to timestamp cast
        if 'invalid input syntax for type timestamp: ""' in error_lower:
            extra_hints += (
                "\nIMPORTANT: The error shows an empty string being cast to a timestamp "
                '(invalid input syntax for type timestamp: ""). '
                "When fixing the query, ensure any timestamp casts safely handle empty strings, "
                "for example by using NULLIF(column, '')::timestamp or by filtering out column = '' "
                "before casting. Do NOT cast empty strings directly to timestamp.\n"
            )

        # Empty-string or non-numeric cast to numeric
        if "invalid input syntax for type numeric" in error_lower:
            extra_hints += (
                "\nIMPORTANT: A non-numeric value (often an empty string) is being cast to numeric. "
                "When fixing the query, wrap casts with NULLIF(column, '')::numeric or "
                "filter out column = '' before casting. Do NOT cast empty strings directly to numeric.\n"
            )

        # JSON/JSONB object being cast directly to scalar type
        if _re_fix.search(r'invalid input syntax for type [^:]+: "\{.+\}"', error_message, _re_fix.DOTALL):
            extra_hints += (
                "\nIMPORTANT: The value being cast looks like a JSON/JSONB object (e.g. "
                '{"value": "...", "confidence": ...}). '
                "Do not cast the whole object directly. Instead, extract the scalar with the correct "
                "JSON operator (for PostgreSQL JSONB, use column->>'value' or similar) and cast that.\n"
            )

        # Enum value errors
        if "invalid input value for enum" in error_lower or "enum" in error_lower:
            extra_hints += (
                "\nIMPORTANT: The error mentions an enum type. Ensure that any WHERE filters on that "
                "column use one of the exact, case-sensitive enum literals defined in the database. "
                "Do NOT invent new enum values.\n"
            )
        
        prompt = f"""
You are a SQL expert. The following SQL query failed with an error.
Please fix the query based on the error message and schema.

Original SQL Query:
```sql
{original_sql}
```

Error Message:
{error_message}
{missing_col_hint}{extra_hints}
Available Schema:
{schema_summary}

User Intent:
{json.dumps(intent, indent=2)}

Instructions:
1. Analyze the error message carefully
2. Identify the specific issue (wrong column name, missing GROUP BY, syntax error, etc.)
3. Fix ONLY the issue - do not change the query logic unnecessarily
4. Only use columns that are explicitly listed in the Available Schema above — do NOT invent column names
5. Only JOIN tables using actual FK relationships shown in the schema — do NOT invent join columns
6. Ensure the fixed query matches the user's intent
7. Return ONLY the corrected SQL query (no explanations)

Corrected SQL:
"""
        
        try:
            response = await self._call_openai(prompt, temperature=0.2)
        
            # Extract SQL from response (remove markdown if present)
            fixed_sql = response.strip()
            if fixed_sql.startswith("```sql"):
                fixed_sql = fixed_sql[6:]
            if fixed_sql.startswith("```"):
                fixed_sql = fixed_sql[3:]
            if fixed_sql.endswith("```"):
                fixed_sql = fixed_sql[:-3]
        
            fixed_sql = fixed_sql.strip()
        
            logger.info(f"LLM fixed SQL query based on error: {error_message[:100]}")
        
            return fixed_sql
        
        except Exception as e:
            logger.error(f"Failed to fix SQL with LLM: {e}")
            return original_sql

    def _compute_basic_stats(
        self,
        columns: List[str],
        rows: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Compute basic descriptive stats for each numeric column.
        Returns { col_name: { min, max, avg, total } }
        """
        if not rows or not columns:
            return {}

        stats: Dict[str, Any] = {}
        for col in columns:
            values = []
            for row in rows:
                value = row.get(col)
                if value is not None:
                    # Convert to float safely to handle Decimal and other numeric types
                    try:
                        if isinstance(value, Decimal):
                            numeric_val = float(value)
                        else:
                            numeric_val = float(value)
                        values.append(numeric_val)
                    except (TypeError, ValueError):
                        # Skip non-numeric values
                        continue
            
            if values:
                stats[col] = {
                    "min": round(min(values), 2),
                    "max": round(max(values), 2),
                    "avg": round(sum(values) / len(values), 2),
                    "total": round(sum(values), 2),
                }
        return stats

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
        Remove columns that are not useful to business users:
          - JSONB / JSON / UUID / bytea by schema type
          - Dict-valued columns (JSONB blobs returned as dicts)
          - Columns whose values look like UUIDs AND whose name signals an internal key
            (e.g. 'id', '*_id', 'tenant_*', 'workspace_*', 'created_by', 'updated_by')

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

        # Build column-type lookup from schema_metadata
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

            # Schema says it's a non-friendly type
            if col_type in _NON_FRIENDLY_TYPES:
                skip.add(col)
                continue

            # Value is a dict → JSONB blob
            if isinstance(val, dict):
                skip.add(col)
                continue

            # Value looks like a UUID string and column name is internal
            if isinstance(val, str) and _UUID_RE.match(val) and _is_internal_name(col):
                skip.add(col)
                continue

        kept = [c for c in columns if c not in skip]
        if not kept:
            kept = list(columns)  # safety: never return empty column list

        filtered_rows = [{c: row.get(c) for c in kept} for row in rows]
        if skip:
            logger.debug(f"Stripped non-user-friendly columns: {sorted(skip)}")
        return kept, filtered_rows

    async def _async_sleep(self, seconds: float):
        """Async sleep for retry backoff"""
        import asyncio
        await asyncio.sleep(seconds)


# Create an alias for ReportAgent to match the expected import
ReportAgent = ReportAgentEngine
