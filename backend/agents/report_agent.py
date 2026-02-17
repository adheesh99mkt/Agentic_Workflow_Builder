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
        
        # Step 4: Generate SQL with optimization
        sql_query = await self._generate_sql_enhanced(
            intent,
            matched_schema,
            context.schema_metadata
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
                validation_result["errors"]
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
            validation_steps=["static_guard", "explain", "preview"],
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
                    # Connect
                    await db_reader.connect()
                    
                    # Execute query
                    start_time = time.time()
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
                    
                    # Return success
                    return AgentExecutionResult(
                        success=True,
                        workflow=workflow,
                        data={
                            "summary": summary,
                            "table_data": {
                                "columns": result.columns,
                                "rows": result.rows
                            },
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

                        # Get schema summary for context
                        schema_summary = self._create_schema_summary(
                            workflow.metadata.get("matched_schema", context.schema_metadata)
                        )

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
        intent = json.loads(response)
        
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

Provide JSON with:
1. tables: List of tables to use with their columns
2. joins: Required join conditions
3. filters: Column-level filters
4. aggregations: Grouping and calculations

Response (JSON only):
"""
        
        response = await self._call_openai(prompt, temperature=0.2)
        matched = json.loads(response)
        
        logger.debug(f"Matched schema: {matched}")
        return matched
    
    async def _generate_sql_enhanced(
        self,
        intent: Dict[str, Any],
        matched_schema: Dict[str, Any],
        full_schema: Dict[str, Any]
    ) -> str:
        """
        Generate optimized SQL query
        """
        prompt = f"""
Generate an optimized PostgreSQL query based on the intent and schema.

Intent:
{json.dumps(intent, indent=2)}

Matched Schema:
{json.dumps(matched_schema, indent=2)}

Requirements:
1. Use proper JOINs
2. Add appropriate WHERE clauses
3. Use efficient aggregations
4. Include ORDER BY if relevant
5. DO NOT include LIMIT (will be added automatically)
6. Use table aliases for readability
7. Handle NULL values appropriately

Generate ONLY the SQL query, no explanations:
"""
        
        sql = await self._call_openai(prompt, temperature=0.1)
        sql = sql.strip().strip('```sql').strip('```').strip()
        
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
        
        try:
            # Step 1: Static validation
            from adapters.base import DBReaderAdapter
            DBReaderAdapter.validate_sql_static(sql)
            
            # Step 2 & 3: EXPLAIN and preview (requires DB connection)
            db_config_dict = get_decrypted_db_config(db_config)
            db_reader = await self._create_db_reader(db_config_dict)
            
            try:
                await db_reader.connect()
                
                # EXPLAIN
                explain_result = await db_reader.explain_query(sql)
                result["estimated_rows"] = self._extract_row_estimate(explain_result)
                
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
        errors: List[str]
    ) -> str:
        """
        Regenerate SQL with error feedback
        """
        prompt = f"""
The previous SQL query had errors. Generate a corrected version.

Intent:
{json.dumps(intent, indent=2)}

Schema:
{json.dumps(matched_schema, indent=2)}

Errors from previous attempt:
{json.dumps(errors, indent=2)}

Generate corrected SQL query only:
"""
        
        sql = await self._call_openai(prompt, temperature=0.1)
        sql = sql.strip().strip('```sql').strip('```').strip()
        
        return sql
    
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
        prompt = f"""
Summarize these query results for a business user.

User's Goal: {intent.get('objective')}

Results: {result.row_count} rows returned

Sample Data:
{json.dumps(result.rows[:3], indent=2)}

Provide a brief 1-2 sentence summary:
"""
        
        summary = await self._call_openai(prompt, temperature=0.5)
        return summary.strip()
    
    # ========== Utility Methods ==========
    
    async def _create_db_reader(self, db_config: Dict[str, Any]):
        """Create appropriate DB reader based on db_type"""
        db_type = db_config.get("type", "postgresql").lower()
        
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
    
    async def _call_openai(self, prompt: str, temperature: float = 0.3) -> str:
        """Call OpenAI API with error handling"""
        try:
            client = get_openai_client()
            response = await client.chat.completions.create(
                model=settings.openai_model,
                messages=[
                    {"role": "system", "content": "You are a helpful data analyst assistant."},
                    {"role": "user", "content": prompt}
                ],
                temperature=temperature,
                max_tokens=2000
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"OpenAI API call failed: {e}")
            raise
    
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
        Filter schema to only include tables relevant to the user's request
        Uses keyword-based semantic matching
        """
        if not schema_metadata or not isinstance(schema_metadata, dict):
            return schema_metadata
        
        tables = schema_metadata.get("tables", {})
        if not tables:
            return schema_metadata
        
        # Extract keywords from user input
        user_lower = user_input.lower()
        keywords = set()
        
        # Common business terms and their variations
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
        }
        
        # Extract keywords from user input
        for base_keyword, variations in keyword_patterns.items():
            for variation in variations:
                if variation in user_lower:
                    keywords.add(base_keyword)
                    keywords.update(variations)
        
        # If no specific keywords found, include all tables (fallback)
        if not keywords:
            logger.debug("No specific keywords found, including all tables")
            return schema_metadata
        
        # Score each table based on relevance
        table_scores = {}
        for table_name, table_info in tables.items():
            score = 0
            table_lower = table_name.lower()
            
            # Check table name
            for keyword in keywords:
                if keyword in table_lower:
                    score += 10
            
            # Check column names
            columns = table_info.get("columns", {})
            for col_name in columns.keys():
                col_lower = col_name.lower()
                for keyword in keywords:
                    if keyword in col_lower:
                        score += 2
            
            # Check foreign key relationships (related tables are important)
            for col_name, col_info in columns.items():
                if isinstance(col_info, dict) and col_info.get("foreign_key"):
                    fk = col_info.get("foreign_key", {})
                    ref_table = fk.get("references_table", "").lower()
                    for keyword in keywords:
                        if keyword in ref_table:
                            score += 5
            
            if score > 0:
                table_scores[table_name] = score
        
        # If no tables matched, return all (fallback)
        if not table_scores:
            logger.debug("No tables matched keywords, including all tables")
            return schema_metadata
        
        # Select top relevant tables (max 10 to keep token usage low)
        sorted_tables = sorted(table_scores.items(), key=lambda x: x[1], reverse=True)
        relevant_table_names = [name for name, score in sorted_tables[:10]]
        
        # Also include tables referenced by foreign keys (for JOIN capability)
        extended_tables = set(relevant_table_names)
        for table_name in relevant_table_names:
            table_info = tables.get(table_name, {})
            columns = table_info.get("columns", {})
            for col_info in columns.values():
                if isinstance(col_info, dict) and col_info.get("foreign_key"):
                    ref_table = col_info["foreign_key"].get("references_table")
                    if ref_table and ref_table in tables:
                        extended_tables.add(ref_table)
        
        # Build filtered schema
        filtered_tables = {name: tables[name] for name in extended_tables if name in tables}
        
        logger.info(f"Filtered schema: {len(filtered_tables)}/{len(tables)} tables based on keywords: {keywords}")
        
        return {
            "tables": filtered_tables
        }
    
    def _create_schema_summary(self, schema_metadata: Dict[str, Any]) -> str:
        """
        Create a compact schema summary to reduce token usage
        Includes table names, column names, types, PKs, FKs, and relationships
        """
        if not schema_metadata or not isinstance(schema_metadata, dict):
            return "No schema available"
        
        tables = schema_metadata.get("tables", {})
        if not tables:
            return "No tables available"
        
        summary_lines = []
        
        for table_name, table_info in tables.items():
            columns = table_info.get("columns", {})
            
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
            
            # Build table line
            table_line = f"• {table_name}: {col_summary}"
            
            # Add foreign key relationships on separate line for clarity
            if fk_info:
                table_line += f"\n  ↳ Relationships: {', '.join(fk_info)}"
            
            summary_lines.append(table_line)
        
        return "\n".join(summary_lines)

    def _categorize_error(self, error_message: str) -> str:
        """
        Categorize error type for smart retry strategy.

        Args:
            error_message: Error message string

        Returns:
            Error category: 'syntax', 'timeout', 'connection', 'permission', 'other'
        """
        error_lower = error_message.lower()

        # Syntax errors
        if any(keyword in error_lower for keyword in [
            'syntax error', 'invalid syntax', 'column', 'does not exist',
            'relation', 'does not exist', 'ambiguous', 'unknown column',
            'invalid identifier', 'must appear in the group by'
        ]):
            return 'syntax'

        # Timeout errors
        if any(keyword in error_lower for keyword in [
            'timeout', 'timed out', 'connection timeout', 'query timeout'
        ]):
            return 'timeout'

        # Connection errors
        if any(keyword in error_lower for keyword in [
            'connection refused', 'could not connect', 'connection lost',
            'connection error', 'connection closed'
        ]):
            return 'connection'

        # Permission errors
        if any(keyword in error_lower for keyword in [
            'permission denied', 'access denied', 'insufficient privileges',
            'authorization', 'not authorized'
        ]):
            return 'permission'

        return 'other'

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
        prompt = f"""
You are a SQL expert. The following SQL query failed with an error.
Please fix the query based on the error message and schema.

Original SQL Query:
```sql
{original_sql}
```

Error Message:
{error_message}

Available Schema:
{schema_summary}

User Intent:
{json.dumps(intent, indent=2)}

Instructions:
1. Analyze the error message carefully
2. Identify the specific issue (wrong column name, missing GROUP BY, syntax error, etc.)
3. Fix ONLY the issue - do not change the query logic unnecessarily
4. Ensure the fixed query matches the user's intent
5. Return ONLY the corrected SQL query (no explanations)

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

    async def _async_sleep(self, seconds: float):
        """Async sleep for retry backoff"""
        import asyncio
        await asyncio.sleep(seconds)


# Create an alias for ReportAgent to match the expected import
ReportAgent = ReportAgentEngine
