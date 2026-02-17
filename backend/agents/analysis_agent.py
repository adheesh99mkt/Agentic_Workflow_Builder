"""
Enhanced Analysis Agent Engine - Production Ready
Performs intelligent data analysis with rule evaluation, anomaly detection, and insights
"""

from backend.agents.base import AgentEngine, AgentContext, AgentWorkflow, AgentExecutionResult
from backend.adapters.base import DBReaderConfig, QueryResult
from backend.adapters.postgres import PostgresReader
from backend.adapters.mysql import MySQLReader
from backend.utils.db_helpers import get_decrypted_db_config
from typing import Dict, Any, List, Optional, Tuple
from config import settings
from backend.agents.visualization_planner import get_visualization_planner
from backend.services.developer.openai_client import get_openai_client
from backend.services.studio.mcp_memory import mcp_memory_service
import json
import logging
import time
import statistics

logger = logging.getLogger(__name__)

# Configure OpenAI


class AnalysisAgentEngine(AgentEngine):
    """
    Enhanced Analysis Agent Engine
    
    Features:
    - Rule-based analysis
    - Anomaly detection (statistical)
    - Threshold monitoring
    - Trend analysis
    - Data quality checks
    - Automated insights generation
    - Risk scoring
    - Comparative analysis
    """
    
    def __init__(self):
        super().__init__(engine_type="analysis", version="2.0")
        self.max_retries = 2
    
    async def create_agent(self, context: AgentContext) -> AgentWorkflow:
        """
        Create analysis agent through AI-guided workflow
        
        Pipeline:
        1. Extract analysis intent
        2. Generate data extraction SQL
        3. Define analysis rules
        4. Configure anomaly detection
        5. Set thresholds and alerts
        6. Validate workflow
        """
        logger.info(f"Creating analysis agent for: {context.user_input}")
        
        # Step 1: Extract analysis intent
        intent = await self._extract_analysis_intent(context.user_input, context.schema_metadata)
        
        # Step 2: Generate SQL for data extraction
        sql_query = await self._generate_analysis_sql(intent, context.schema_metadata)
        
        # Step 3: Define analysis rules
        rules = await self._define_analysis_rules(intent, context.schema_metadata)
        
        # Step 4: Configure anomaly detection
        anomaly_config = await self._configure_anomaly_detection(intent)
        
        # Step 5: Set thresholds
        thresholds = await self._define_thresholds(intent)
        
        # Step 6: Generate explanation
        explanation = await self._generate_analysis_explanation(intent, rules)
        
        # Build workflow
        workflow = AgentWorkflow(
            intent=intent,
            sql_query=sql_query,
            validation_steps=["static_guard", "explain", "preview"],
            explanation=explanation,
            metadata={
                "analysis_type": intent.get("analysis_type", "general"),
                "rules": rules,
                "anomaly_config": anomaly_config,
                "thresholds": thresholds,
                "metrics": intent.get("metrics", [])
            }
        )
        
        logger.info(f"Analysis agent created: {intent.get('analysis_type')}")
        return workflow
    
    async def execute_agent(
        self,
        workflow: AgentWorkflow,
        context: AgentContext
    ) -> AgentExecutionResult:
        """
        Execute analysis agent with comprehensive analysis
        """
        logger.info("Executing analysis agent")
        
        try:
            # Get decrypted DB config
            db_config_dict = get_decrypted_db_config(context.db_config)
            
            # Create DB reader
            db_reader = await self._create_db_reader(db_config_dict)
            
            try:
                # Connect and execute query
                await db_reader.connect()
                
                start_time = time.time()
                result = await db_reader.execute_query(workflow.sql_query)
                execution_time = int((time.time() - start_time) * 1000)
                
                # Perform analysis
                analysis_results = await self._perform_comprehensive_analysis(
                    result,
                    workflow.metadata
                )
                
                # Generate insights
                insights = await self._generate_insights(
                    workflow.intent,
                    result,
                    analysis_results
                )
                
                # Calculate risk score
                risk_score = self._calculate_risk_score(analysis_results)
                
                # Generate chart suggestions
                planner = get_visualization_planner()
                chart_suggestions = planner.suggest_visualizations(
                    data=result.rows,
                    columns=result.columns,
                    intent=workflow.intent
                )
                
                # Return success
                return AgentExecutionResult(
                    success=True,
                    workflow=workflow,
                    data={
                        "query_results": {
                            "columns": result.columns,
                            "rows": result.rows,
                            "row_count": result.row_count
                        },
                        "analysis": analysis_results,
                        "insights": insights,
                        "risk_score": risk_score,
                        "chart_suggestions": chart_suggestions,
                        "execution_time_ms": execution_time,
                        "summary": self._generate_summary(analysis_results, insights)
                    },
                    execution_log={
                        "steps": [
                            "Connected to database",
                            f"Executed query in {execution_time}ms",
                            f"Retrieved {result.row_count} rows",
                            f"Applied {len(workflow.metadata.get('rules', []))} analysis rules",
                            f"Generated {len(insights)} insights"
                        ],
                        "sql": workflow.sql_query
                    }
                )
                
            finally:
                await db_reader.disconnect()
                
        except Exception as e:
            logger.error(f"Analysis agent execution failed: {e}")
            return AgentExecutionResult(
                success=False,
                workflow=workflow,
                error=str(e),
                execution_log={
                    "steps": ["Execution failed"],
                    "error": str(e)
                }
            )
    
    # ========== Analysis Methods ==========
    
    async def _perform_comprehensive_analysis(
        self,
        result: QueryResult,
        metadata: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Perform comprehensive analysis on query results
        """
        analysis = {
            "rule_results": [],
            "anomalies": [],
            "statistics": {},
            "data_quality": {},
            "trends": [],
            "comparisons": []
        }
        
        # Apply rules
        rules = metadata.get("rules", [])
        for rule in rules:
            rule_result = self._apply_rule(result, rule)
            analysis["rule_results"].append(rule_result)
        
        # Detect anomalies
        anomaly_config = metadata.get("anomaly_config", {})
        if anomaly_config.get("enabled", True):
            analysis["anomalies"] = self._detect_anomalies(result, anomaly_config)
        
        # Calculate statistics
        analysis["statistics"] = self._calculate_statistics(result)
        
        # Check data quality
        analysis["data_quality"] = self._check_data_quality(result)
        
        # Analyze trends (if time-series data)
        analysis["trends"] = self._analyze_trends(result)
        
        return analysis
    
    def _apply_rule(self, result: QueryResult, rule: Dict[str, Any]) -> Dict[str, Any]:
        """
        Apply a single analysis rule
        """
        rule_type = rule.get("type")
        column = rule.get("column")
        condition = rule.get("condition")
        threshold = rule.get("threshold")
        
        violations = []
        
        for row in result.rows:
            value = row.get(column)
            
            if value is None:
                continue
            
            violated = False
            
            if condition == "greater_than" and value > threshold:
                violated = True
            elif condition == "less_than" and value < threshold:
                violated = True
            elif condition == "equals" and value == threshold:
                violated = True
            elif condition == "not_equals" and value != threshold:
                violated = True
            
            if violated:
                violations.append({
                    "row": row,
                    "value": value,
                    "threshold": threshold
                })
        
        return {
            "rule": rule.get("name", "Unnamed Rule"),
            "type": rule_type,
            "violations_count": len(violations),
            "violations": violations[:10],  # Limit to first 10
            "passed": len(violations) == 0
        }
    
    def _detect_anomalies(
        self,
        result: QueryResult,
        config: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """
        Detect statistical anomalies using Z-score method
        """
        anomalies = []
        z_threshold = config.get("z_score_threshold", 3.0)
        
        # Find numeric columns
        numeric_columns = []
        if result.rows:
            first_row = result.rows[0]
            for col in result.columns:
                if isinstance(first_row.get(col), (int, float)):
                    numeric_columns.append(col)
        
        # Detect anomalies in each numeric column
        for column in numeric_columns:
            values = [row.get(column) for row in result.rows if row.get(column) is not None]
            
            if len(values) < 3:
                continue
            
            mean = statistics.mean(values)
            stdev = statistics.stdev(values) if len(values) > 1 else 0
            
            if stdev == 0:
                continue
            
            for i, row in enumerate(result.rows):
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
                        "severity": "high" if z_score > 4 else "medium"
                    })
        
        return anomalies
    
    def _calculate_statistics(self, result: QueryResult) -> Dict[str, Any]:
        """
        Calculate descriptive statistics
        """
        stats = {
            "total_rows": result.row_count,
            "columns": {}
        }
        
        if not result.rows:
            return stats
        
        # Calculate stats for each column
        for column in result.columns:
            values = [row.get(column) for row in result.rows if row.get(column) is not None]
            
            col_stats = {
                "non_null_count": len(values),
                "null_count": result.row_count - len(values),
                "null_percentage": round((result.row_count - len(values)) / result.row_count * 100, 2)
            }
            
            # Numeric statistics
            if values and isinstance(values[0], (int, float)):
                col_stats.update({
                    "min": min(values),
                    "max": max(values),
                    "mean": round(statistics.mean(values), 2),
                    "median": round(statistics.median(values), 2),
                    "stdev": round(statistics.stdev(values), 2) if len(values) > 1 else 0
                })
            
            # String statistics
            elif values and isinstance(values[0], str):
                col_stats.update({
                    "unique_count": len(set(values)),
                    "most_common": max(set(values), key=values.count) if values else None
                })
            
            stats["columns"][column] = col_stats
        
        return stats
    
    def _check_data_quality(self, result: QueryResult) -> Dict[str, Any]:
        """
        Check data quality issues
        """
        quality = {
            "issues": [],
            "score": 100.0,
            "checks": []
        }
        
        if not result.rows:
            return quality
        
        # Check for high null percentage
        for column in result.columns:
            null_count = sum(1 for row in result.rows if row.get(column) is None)
            null_pct = (null_count / result.row_count) * 100
            
            if null_pct > 50:
                quality["issues"].append({
                    "type": "high_null_percentage",
                    "column": column,
                    "percentage": round(null_pct, 2),
                    "severity": "high"
                })
                quality["score"] -= 10
        
        # Check for duplicates (if ID column exists)
        id_columns = [col for col in result.columns if 'id' in col.lower()]
        for id_col in id_columns:
            values = [row.get(id_col) for row in result.rows if row.get(id_col) is not None]
            if len(values) != len(set(values)):
                quality["issues"].append({
                    "type": "duplicate_ids",
                    "column": id_col,
                    "severity": "high"
                })
                quality["score"] -= 15
        
        quality["score"] = max(0, quality["score"])
        
        return quality
    
    def _analyze_trends(self, result: QueryResult) -> List[Dict[str, Any]]:
        """
        Analyze trends in time-series data
        """
        trends = []
        
        # Look for date/time columns
        date_columns = [col for col in result.columns if any(
            keyword in col.lower() for keyword in ['date', 'time', 'created', 'updated']
        )]
        
        if not date_columns or len(result.rows) < 3:
            return trends
        
        # Simple trend detection (increasing/decreasing)
        numeric_columns = []
        if result.rows:
            first_row = result.rows[0]
            for col in result.columns:
                if isinstance(first_row.get(col), (int, float)):
                    numeric_columns.append(col)
        
        for num_col in numeric_columns:
            values = [row.get(num_col) for row in result.rows if row.get(num_col) is not None]
            
            if len(values) < 3:
                continue
            
            # Calculate simple trend
            first_half_avg = statistics.mean(values[:len(values)//2])
            second_half_avg = statistics.mean(values[len(values)//2:])
            
            change_pct = ((second_half_avg - first_half_avg) / first_half_avg * 100) if first_half_avg != 0 else 0
            
            if abs(change_pct) > 10:
                trends.append({
                    "column": num_col,
                    "direction": "increasing" if change_pct > 0 else "decreasing",
                    "change_percentage": round(change_pct, 2),
                    "significance": "high" if abs(change_pct) > 50 else "medium"
                })
        
        return trends
    
    def _calculate_risk_score(self, analysis: Dict[str, Any]) -> Dict[str, Any]:
        """
        Calculate overall risk score based on analysis results
        """
        risk_score = 0
        risk_factors = []
        
        # Rule violations
        rule_results = analysis.get("rule_results", [])
        failed_rules = [r for r in rule_results if not r.get("passed")]
        if failed_rules:
            risk_score += len(failed_rules) * 10
            risk_factors.append(f"{len(failed_rules)} rule violations")
        
        # Anomalies
        anomalies = analysis.get("anomalies", [])
        high_severity = [a for a in anomalies if a.get("severity") == "high"]
        if high_severity:
            risk_score += len(high_severity) * 15
            risk_factors.append(f"{len(high_severity)} high-severity anomalies")
        
        # Data quality
        quality = analysis.get("data_quality", {})
        if quality.get("score", 100) < 70:
            risk_score += (100 - quality.get("score", 100)) / 2
            risk_factors.append("Low data quality")
        
        # Cap at 100
        risk_score = min(100, risk_score)
        
        return {
            "score": round(risk_score, 2),
            "level": "high" if risk_score > 70 else "medium" if risk_score > 30 else "low",
            "factors": risk_factors
        }
    
    async def _generate_insights(
        self,
        intent: Dict[str, Any],
        result: QueryResult,
        analysis: Dict[str, Any]
    ) -> List[str]:
        """
        Generate AI-powered insights from analysis
        """
        prompt = f"""
Based on this data analysis, generate 3-5 key insights for a business user.

Analysis Goal: {intent.get('objective')}

Data Summary:
- Total Rows: {result.row_count}
- Rule Violations: {sum(1 for r in analysis.get('rule_results', []) if not r.get('passed'))}
- Anomalies Detected: {len(analysis.get('anomalies', []))}
- Data Quality Score: {analysis.get('data_quality', {}).get('score', 100)}

Statistics:
{json.dumps(analysis.get('statistics', {}), indent=2)}

Provide insights as a JSON array of strings:
"""
        
        try:
            response = await self._call_openai(prompt, temperature=0.5)
            insights = json.loads(response)
            return insights if isinstance(insights, list) else [response]
        except:
            # Fallback to rule-based insights
            return self._generate_fallback_insights(analysis)
    
    def _generate_fallback_insights(self, analysis: Dict[str, Any]) -> List[str]:
        """
        Generate insights without AI
        """
        insights = []
        
        # Rule violations
        failed_rules = [r for r in analysis.get("rule_results", []) if not r.get("passed")]
        if failed_rules:
            insights.append(f"Found {len(failed_rules)} rule violations requiring attention")
        
        # Anomalies
        anomalies = analysis.get("anomalies", [])
        if anomalies:
            insights.append(f"Detected {len(anomalies)} statistical anomalies in the data")
        
        # Data quality
        quality_score = analysis.get("data_quality", {}).get("score", 100)
        if quality_score < 80:
            insights.append(f"Data quality score is {quality_score}%, consider data cleanup")
        
        # Trends
        trends = analysis.get("trends", [])
        for trend in trends[:2]:
            insights.append(
                f"{trend['column']} is {trend['direction']} by {trend['change_percentage']}%"
            )
        
        return insights or ["No significant insights detected"]
    
    def _generate_summary(
        self,
        analysis: Dict[str, Any],
        insights: List[str]
    ) -> str:
        """
        Generate executive summary
        """
        risk = analysis.get("risk_score", {})
        
        summary = f"Analysis completed with {risk.get('level', 'unknown')} risk level. "
        summary += f"Key findings: {'; '.join(insights[:3])}"
        
        return summary
    
    # ========== Intent Extraction Methods ==========
    
    async def _extract_analysis_intent(
        self,
        user_input: str,
        schema_metadata: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Extract analysis intent from user input
        """
        # Filter schema to only relevant tables
        filtered_schema = self._filter_relevant_tables(user_input, schema_metadata)
        schema_summary = self._create_schema_summary(filtered_schema)
        
        prompt = f"""
Extract the analysis intent from the user's request.

User Request: "{user_input}"

Schema (filtered to relevant tables):
{schema_summary}

Provide JSON with:
1. objective: What analysis to perform
2. analysis_type: Type (threshold_monitoring, anomaly_detection, trend_analysis, data_quality, comparative)
3. metrics: List of metrics to analyze
4. entities: Tables/columns involved
5. conditions: Any filtering conditions

Response (JSON only):
"""
        
        response = await self._call_openai(prompt, temperature=0.3)
        intent = json.loads(response)
        
        return intent
    
    async def _generate_analysis_sql(
        self,
        intent: Dict[str, Any],
        schema_metadata: Dict[str, Any]
    ) -> str:
        """
        Generate SQL for data extraction
        """
        schema_summary = self._create_schema_summary(schema_metadata)
        
        prompt = f"""
Generate SQL query to extract data for analysis.

Intent:
{json.dumps(intent, indent=2)}

Schema (summary):
{schema_summary}

Generate ONLY the SQL query:
"""
        
        sql = await self._call_openai(prompt, temperature=0.1)
        sql = sql.strip().strip('```sql').strip('```').strip()
        
        return sql
    
    async def _define_analysis_rules(
        self,
        intent: Dict[str, Any],
        schema_metadata: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """
        Define analysis rules based on intent
        """
        # Simple rule generation (can be enhanced)
        rules = []
        
        metrics = intent.get("metrics", [])
        for metric in metrics:
            rules.append({
                "name": f"Check {metric}",
                "type": "threshold",
                "column": metric,
                "condition": "greater_than",
                "threshold": 0
            })
        
        return rules
    
    async def _configure_anomaly_detection(
        self,
        intent: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Configure anomaly detection parameters
        """
        return {
            "enabled": True,
            "method": "z_score",
            "z_score_threshold": 3.0,
            "min_data_points": 10
        }
    
    async def _define_thresholds(
        self,
        intent: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Define alert thresholds
        """
        return {
            "critical": 90,
            "warning": 70,
            "info": 50
        }
    
    async def _generate_analysis_explanation(
        self,
        intent: Dict[str, Any],
        rules: List[Dict[str, Any]]
    ) -> str:
        """
        Generate explanation of analysis
        """
        return f"This analysis agent monitors {intent.get('objective')} using {len(rules)} rules and statistical anomaly detection."
    
    # ========== Utility Methods ==========
    
    async def _create_db_reader(self, db_config: Dict[str, Any]):
        """Create appropriate DB reader"""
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
        """Call OpenAI API"""
        try:
            client = get_openai_client()
            response = await client.chat.completions.create(
                model=settings.openai_model,
                messages=[
                    {"role": "system", "content": "You are a data analysis expert."},
                    {"role": "user", "content": prompt}
                ],
                temperature=temperature,
                max_tokens=2000
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"OpenAI API call failed: {e}")
            raise
    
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
            
            # Check foreign key relationships
            for col_name, col_info in columns.items():
                if isinstance(col_info, dict) and col_info.get("foreign_key"):
                    fk = col_info.get("foreign_key", {})
                    ref_table = fk.get("references_table", "").lower()
                    for keyword in keywords:
                        if keyword in ref_table:
                            score += 5
            
            if score > 0:
                table_scores[table_name] = score
        
        # If no tables matched, return all
        if not table_scores:
            logger.debug("No tables matched keywords, including all tables")
            return schema_metadata
        
        # Select top relevant tables (max 10)
        sorted_tables = sorted(table_scores.items(), key=lambda x: x[1], reverse=True)
        relevant_table_names = [name for name, score in sorted_tables[:10]]
        
        # Include tables referenced by foreign keys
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


# Create an alias for AnalysisAgent to match the expected import
AnalysisAgent = AnalysisAgentEngine
