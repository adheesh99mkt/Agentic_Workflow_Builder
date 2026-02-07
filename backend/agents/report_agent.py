"""
Report Agent Engine
Generates SQL reports through AI-guided workflow
"""

from agents.base import AgentEngine, AgentContext, AgentWorkflow, AgentExecutionResult
from adapters.base import DBReaderConfig, SecurityError, QueryError
from adapters.postgres import PostgresReader
from config import settings
from typing import Dict, Any, Optional
import openai
import json
import logging

logger = logging.getLogger(__name__)

openai.api_key = settings.openai_api_key


class ReportAgentEngine(AgentEngine):
    """
    Report Agent Engine
    
    Pipeline:
    1. Intent extraction (structured JSON)
    2. Clarification loop (max 2-3 rounds)
    3. Schema matching
    4. SQL generation
    5. 3-step validation loop
    6. Natural language explanation
    7. Preview rows (LIMIT 5)
    8. Human confirmation
    9. Store workflow
    """
    
    def __init__(self):
        super().__init__(engine_type="report", version="1.0")
        self.max_clarification_rounds = 3
        self.max_sql_retries = 3
    
    async def create_agent(self, context: AgentContext) -> AgentWorkflow:
        """
        Create report agent through interactive workflow
        """
        execution_log = {
            "steps": [],
            "clarifications": [],
            "sql_attempts": []
        }
        
        try:
            # Step 1: Extract intent
            logger.info("Step 1: Extracting intent")
            intent = await self._extract_intent(context.user_input, context.schema_metadata)
            execution_log["steps"].append({"step": "intent_extraction", "result": intent})
            
            # Step 2: Clarification loop (if needed)
            logger.info("Step 2: Clarification loop")
            clarified_intent = await self._clarification_loop(
                intent,
                context,
                execution_log
            )
            
            # Step 3: Schema matching
            logger.info("Step 3: Schema matching")
            matched_schema = self._match_schema(clarified_intent, context.schema_metadata)
            execution_log["steps"].append({"step": "schema_matching", "result": matched_schema})
            
            # Step 4: SQL generation with validation
            logger.info("Step 4: SQL generation")
            sql_query = await self._generate_and_validate_sql(
                clarified_intent,
                matched_schema,
                context,
                execution_log
            )
            
            # Step 5: Generate explanation
            logger.info("Step 5: Generating explanation")
            explanation = await self._generate_explanation(sql_query, clarified_intent)
            execution_log["steps"].append({"step": "explanation", "result": explanation})
            
            # Step 6: Preview execution
            logger.info("Step 6: Preview execution")
            preview_data = await self._preview_query(sql_query, context)
            execution_log["steps"].append({
                "step": "preview",
                "row_count": preview_data["row_count"]
            })
            
            # Create workflow
            workflow = AgentWorkflow(
                intent=clarified_intent,
                sql_query=sql_query,
                validation_steps=execution_log["sql_attempts"],
                explanation=explanation,
                preview_data=preview_data
            )
            
            logger.info("Report agent workflow created successfully")
            return workflow
            
        except Exception as e:
            logger.error(f"Failed to create report agent: {e}")
            raise
    
    async def execute_agent(
        self,
        workflow: AgentWorkflow,
        context: AgentContext
    ) -> AgentExecutionResult:
        """
        Execute stored report agent workflow
        """
        execution_log = {
            "workflow_id": workflow.intent.get("id"),
            "execution_steps": []
        }
        
        try:
            # Execute SQL query
            logger.info("Executing report query")
            
            # Create DB reader
            db_config = DBReaderConfig(**context.db_config)
            reader = PostgresReader(db_config, max_rows=settings.max_query_rows)
            
            await reader.connect()
            
            try:
                result = await reader.execute_query(workflow.sql_query)
                
                execution_log["execution_steps"].append({
                    "step": "query_execution",
                    "row_count": result.row_count,
                    "execution_time_ms": result.execution_time_ms
                })
                
                # Format output
                output_data = {
                    "summary": workflow.explanation,
                    "table_data": {
                        "columns": result.columns,
                        "rows": result.rows
                    },
                    "suggested_charts": self._suggest_charts(result),
                    "row_count": result.row_count,
                    "execution_time_ms": result.execution_time_ms
                }
                
                return AgentExecutionResult(
                    success=True,
                    workflow=workflow,
                    data=output_data,
                    execution_log=execution_log
                )
                
            finally:
                await reader.disconnect()
                
        except Exception as e:
            logger.error(f"Report execution failed: {e}")
            execution_log["error"] = str(e)
            
            return AgentExecutionResult(
                success=False,
                workflow=workflow,
                error=str(e),
                execution_log=execution_log
            )
    
    async def _extract_intent(
        self,
        user_input: str,
        schema_metadata: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Extract structured intent from user input"""
        
        prompt = f"""
Extract the reporting intent from this user request.

User Request: {user_input}

Available Schema:
{json.dumps(schema_metadata, indent=2)}

Return a JSON object with:
{{
    "objective": "clear description of what user wants",
    "entities": ["list of tables/columns mentioned"],
    "filters": ["any filtering conditions"],
    "aggregations": ["any grouping or calculations"],
    "time_range": "any time period mentioned",
    "needs_clarification": true/false,
    "clarification_questions": ["questions if unclear"]
}}
"""
        
        response = await openai.ChatCompletion.acreate(
            model=settings.openai_model,
            messages=[
                {"role": "system", "content": "You are a data analyst extracting reporting requirements."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3
        )
        
        intent_text = response.choices[0].message.content
        intent = json.loads(intent_text)
        
        return intent
    
    async def _clarification_loop(
        self,
        intent: Dict[str, Any],
        context: AgentContext,
        execution_log: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Interactive clarification loop
        (In production, this would be async with user interaction)
        """
        # For now, return intent as-is
        # In production, implement multi-turn conversation
        return intent
    
    def _match_schema(
        self,
        intent: Dict[str, Any],
        schema_metadata: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Match intent to schema elements"""
        
        matched = {
            "tables": [],
            "columns": [],
            "relationships": []
        }
        
        # Simple matching based on entity names
        entities = intent.get("entities", [])
        
        for table in schema_metadata.get("tables", []):
            table_name = table["name"]
            if any(entity.lower() in table_name.lower() for entity in entities):
                matched["tables"].append(table)
        
        return matched
    
    async def _generate_and_validate_sql(
        self,
        intent: Dict[str, Any],
        matched_schema: Dict[str, Any],
        context: AgentContext,
        execution_log: Dict[str, Any]
    ) -> str:
        """
        Generate SQL with 3-step validation loop
        """
        for attempt in range(self.max_sql_retries):
            logger.info(f"SQL generation attempt {attempt + 1}")
            
            # Generate SQL
            sql = await self._generate_sql(intent, matched_schema)
            
            execution_log["sql_attempts"].append({
                "attempt": attempt + 1,
                "sql": sql,
                "validation": []
            })
            
            # Validate
            try:
                # Step 1: Static validation
                db_config = DBReaderConfig(**context.db_config)
                reader = PostgresReader(db_config)
                reader.validate_query_safety(sql)
                
                execution_log["sql_attempts"][-1]["validation"].append({
                    "step": "static_check",
                    "passed": True
                })
                
                # Step 2: EXPLAIN check
                await reader.connect()
                try:
                    await reader.explain_query(sql)
                    execution_log["sql_attempts"][-1]["validation"].append({
                        "step": "explain_check",
                        "passed": True
                    })
                finally:
                    await reader.disconnect()
                
                # Step 3: Preview execution
                # (done separately in preview step)
                
                return sql
                
            except (SecurityError, QueryError) as e:
                logger.warning(f"SQL validation failed: {e}")
                execution_log["sql_attempts"][-1]["validation"].append({
                    "step": "validation_failed",
                    "error": str(e)
                })
                
                if attempt == self.max_sql_retries - 1:
                    raise
        
        raise QueryError("Failed to generate valid SQL after max retries")
    
    async def _generate_sql(
        self,
        intent: Dict[str, Any],
        matched_schema: Dict[str, Any]
    ) -> str:
        """Generate SQL query using LLM"""
        
        prompt = f"""
Generate a PostgreSQL SELECT query for this requirement.

Intent: {json.dumps(intent, indent=2)}

Schema: {json.dumps(matched_schema, indent=2)}

Requirements:
- Use only SELECT statements
- Include proper JOINs if needed
- Add WHERE clauses for filters
- Use GROUP BY for aggregations
- Return clean, executable SQL

Return only the SQL query, no explanations.
"""
        
        response = await openai.ChatCompletion.acreate(
            model=settings.openai_model,
            messages=[
                {"role": "system", "content": "You are an expert SQL developer."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.1
        )
        
        sql = response.choices[0].message.content.strip()
        
        # Clean up markdown code blocks if present
        if sql.startswith("```"):
            sql = sql.split("```")[1]
            if sql.startswith("sql"):
                sql = sql[3:]
            sql = sql.strip()
        
        return sql
    
    async def _generate_explanation(
        self,
        sql: str,
        intent: Dict[str, Any]
    ) -> str:
        """Generate natural language explanation of the query"""
        
        prompt = f"""
Explain this SQL query in simple business terms.

SQL: {sql}

Original Intent: {intent.get('objective')}

Provide a 2-3 sentence explanation of what this query returns.
"""
        
        response = await openai.ChatCompletion.acreate(
            model=settings.openai_model,
            messages=[
                {"role": "system", "content": "You are a data analyst explaining queries to business users."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.5
        )
        
        return response.choices[0].message.content.strip()
    
    async def _preview_query(
        self,
        sql: str,
        context: AgentContext
    ) -> Dict[str, Any]:
        """Execute query with LIMIT 5 for preview"""
        
        db_config = DBReaderConfig(**context.db_config)
        reader = PostgresReader(db_config, max_rows=settings.max_preview_rows)
        
        await reader.connect()
        
        try:
            result = await reader.execute_query(sql, limit=5)
            
            return {
                "columns": result.columns,
                "rows": result.rows,
                "row_count": result.row_count
            }
        finally:
            await reader.disconnect()
    
    def _suggest_charts(self, result) -> list[Dict[str, Any]]:
        """Suggest appropriate chart types based on data"""
        
        suggestions = []
        
        # Simple heuristics
        if len(result.columns) == 2:
            suggestions.append({
                "type": "bar",
                "x": result.columns[0],
                "y": result.columns[1]
            })
        
        if len(result.columns) >= 3:
            suggestions.append({
                "type": "table",
                "columns": result.columns
            })
        
        return suggestions
