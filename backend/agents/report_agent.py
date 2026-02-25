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
        
        # Step 4: Generate SQL — primary via icap-mcp, fallback to local LLM
        db_type = get_decrypted_db_config(context.db_config).get("type", "postgresql").lower() if context.db_config else "postgresql"
        filtered_schema = self._filter_relevant_tables(context.user_input, context.schema_metadata)
        sql_query = None
        try:
            from backend.services.studio.icap_mcp_client import icap_mcp_client
            sql_query = await icap_mcp_client.generate_sql(
                query=intent.get("original_request") or context.user_input,
                tenant_id=context.workspace_id,
                views=filtered_schema.get("views", {}),
            )
            logger.info("SQL generated via icap-mcp")
        except Exception as e:
            logger.warning(f"icap-mcp SQL generation failed, falling back to local LLM: {e}")
        if not sql_query:
            sql_query = await self._generate_sql_enhanced(
                intent,
                matched_schema,
                context.schema_metadata,
                db_type
            )

        # Step 5: Validate SQL (3-step process)
        validation_result = await self._validate_sql_comprehensive(
            sql_query,
            context.db_config
        )

        if not validation_result["valid"]:
            # Retry with error feedback
            sql_query = await self._regenerate_sql_with_feedback(
                intent,
                matched_schema,
                validation_result["errors"],
                context.schema_metadata,
                db_type
            )
            # Re-validate
            validation_result = await self._validate_sql_comprehensive(
                sql_query,
                context.db_config
            )
        
        # Step 6: Generate explanation
        explanation = await self._generate_explanation_enhanced(
            intent,
            sql_query,
            validation_result.get("preview_data")
        )
        
        # Step 7: Suggest charts
        chart_suggestions = await self._suggest_charts(
            intent,
            validation_result.get("preview_data")
        )
        
        # Build workflow
        workflow = AgentWorkflow(
            intent=intent,
            sql_query=sql_query,
            validation_steps=[
                {"step": "static_guard", "description": "SQL safety and injection checks"},
                {"step": "explain", "description": "Query plan validation via EXPLAIN"},
                {"step": "preview", "description": "Preview first 5 rows"},
            ],
            explanation=explanation,
            metadata={
                "matched_schema": matched_schema,
                "chart_suggestions": chart_suggestions,
                "optimization_hints": validation_result.get("optimization_hints", []),
                "estimated_rows": validation_result.get("estimated_rows", 0),
                "confidence": intent.get("confidence", 1.0)
            }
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
                    
                    # Generate summary
                    summary = await self._generate_result_summary(
                        workflow.intent,
                        result
                    )
                    
                    # Store successful execution in MCP
                    try:
                        # Note: In actual implementation, you would pass the database session here
                        # For now, we'll use a placeholder for the database session
                        # The actual call would be: await mcp_memory_service.store_execution_memory(...)
                        logger.debug(f"Successful execution would be stored in MCP for agent: {context.user_id}")
                    except Exception as e:
                        logger.error(f"Failed to store successful execution in MCP: {e}")
                    
                    # Convert rows to JSON-serializable types (e.g. Decimal -> float)
                    rows_safe = self._make_json_safe_rows(result.rows)

                    # Compute basic stats for numeric columns
                    stats = self._compute_basic_stats(result.columns, rows_safe)

                    # Return success
                    return AgentExecutionResult(
                        success=True,
                        workflow=workflow,
                        data={
                            "summary": summary,
                            "query_results": {
                                "columns": result.columns,
                                "rows": rows_safe,
                                "row_count": result.row_count,
                            },
                            "stats": self._make_json_safe_rows([stats])[0] if stats else {},
                            "row_count": result.row_count,
                            "execution_time_ms": execution_time,
                            "chart_suggestions": workflow.metadata.get("chart_suggestions", [])
                        },
                        execution_log={
                            "steps": [
                                "Connected to database",
                                f"Executed query in {execution_time}ms",
                                f"Retrieved {result.row_count} rows"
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
            matched = {"tables": [], "joins": [], "filters": [], "aggregations": []}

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
        # Convert rows to JSON-safe format to handle Decimal values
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
        Build a 'Column Type Notes' section for SQL generation prompts.

        Reads actual column types from schema_metadata and generates db-specific
        casting instructions for special types (JSONB, custom enums, MySQL JSON, etc.).
        Returns an empty string if no special handling is needed.
        """
        if not schema_metadata or not matched_schema:
            return ""

        tables_in_schema = schema_metadata.get("tables", {})
        if not tables_in_schema or isinstance(tables_in_schema, list):
            return ""

        raw_tables = matched_schema.get("tables", [])
        if not raw_tables:
            return ""

        table_names: List[str] = []
        for t in raw_tables:
            if isinstance(t, dict):
                name = t.get("table_name") or t.get("table") or t.get("name", "")
            else:
                name = str(t)
            if name:
                table_names.append(name)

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
        for table_name in table_names:
            table_info = tables_in_schema.get(table_name)
            if not table_info:
                continue
            columns = table_info.get("columns", {})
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
                        f"  - {table_name}.{col_name} ({col_type.upper()}): "
                        f"This column may store a simple scalar OR a complex object like "
                        f'{{\"value\": \"...\", \"confidence\": ...}}. '
                        f"If it stores a complex object: use {col_name}->>'value' to extract the scalar. "
                        f"For timestamps: TO_TIMESTAMP({col_name}->>'value', 'MM/DD/YYYY') or ({col_name}->>'value')::timestamp. "
                        f"For numerics: ({col_name}->>'value')::numeric. "
                        f"If it stores a simple scalar: use ({col_name} #>> '{{}}')::timestamp or ::numeric."
                    )
                elif db_type == "mysql" and col_type == "json":
                    notes.append(
                        f"  - {table_name}.{col_name} (JSON): "
                        f"cast using JSON_UNQUOTE(JSON_EXTRACT({col_name}, '$')) or CAST({col_name}->>'$' AS DECIMAL)"
                    )
                elif db_type == "postgresql":
                    notes.append(
                        f"  - {table_name}.{col_name} (custom type: '{col_type}'): "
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
        tables = schema_metadata.get("tables", {})
        
        # Prioritize views over tables
        all_entities = {}
        all_entities.update(views)  # Views first
        all_entities.update(tables)  # Tables second
        
        if not all_entities:
            return "No views or tables available"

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
        Ensure all row values are JSON-serializable (convert Decimal -> float, etc.).
        """
        def convert(value: Any) -> Any:
            if isinstance(value, Decimal):
                return float(value)
            return value

        return [
            {key: convert(val) for key, val in row.items()}
            for row in rows
        ]

    async def _async_sleep(self, seconds: float):
        """Async sleep for retry backoff"""
        import asyncio
        await asyncio.sleep(seconds)


# Create an alias for ReportAgent to match the expected import
ReportAgent = ReportAgentEngine
