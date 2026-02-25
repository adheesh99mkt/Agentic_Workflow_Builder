"""
Domain Expert Builder Agent Engine
Transforms industry templates into working agents aligned with workspace schemas.

This builder is a domain-specialized intelligence layer that:
- Understands industry-specific templates
- Maps domain vocabulary to workspace schema
- Enriches intent with domain knowledge
- Produces agent specifications for Report or Analysis builders

It does NOT execute queries or access DB directly.
It only produces Agent Blueprint JSON.
"""

from backend.agents.base import AgentEngine, AgentContext, AgentWorkflow, AgentExecutionResult
from typing import Dict, Any, List, Optional
from backend.config import settings
from backend.services.developer.openai_client import get_openai_client
from backend.services.studio.mcp_memory import mcp_memory_service
from decimal import Decimal
import json
import logging

logger = logging.getLogger(__name__)

# Domain configurations: industry-specific knowledge bases
DOMAIN_CONFIGS = {
    "retail": {
        "name": "Retail / E-commerce",
        "core_entities": ["product", "order", "customer", "category", "inventory", "payment"],
        "core_metrics": ["revenue", "order_count", "average_order_value", "conversion_rate", "return_rate"],
        "core_patterns": ["seasonal_sales", "inventory_turnover", "customer_churn", "price_elasticity"],
        "mandatory_considerations": ["seasonality", "promotions", "discounts", "returns"],
        "risk_flags": ["stockout_risk", "overstock", "high_return_rate", "margin_erosion"],
        "vocabulary": {
            "SKU": "product",
            "cart": "order",
            "basket": "order",
            "shopper": "customer",
            "checkout": "payment",
            "catalog": "product",
            "aisle": "category"
        }
    },
    "fintech": {
        "name": "Fintech / Banking",
        "core_entities": ["transaction", "account", "customer", "payment", "invoice", "vendor"],
        "core_metrics": ["transaction_volume", "fraud_rate", "processing_time", "settlement_rate"],
        "core_patterns": ["fraud_detection", "payment_anomaly", "settlement_delay", "compliance_breach"],
        "mandatory_considerations": ["regulatory_compliance", "anti_money_laundering", "kyc", "pci_dss"],
        "risk_flags": ["fraud_risk", "compliance_violation", "suspicious_activity", "duplicate_payment"],
        "vocabulary": {
            "ledger": "transaction",
            "debit": "transaction",
            "credit": "transaction",
            "beneficiary": "customer",
            "remittance": "payment"
        }
    },
    "healthcare": {
        "name": "Healthcare",
        "core_entities": ["patient", "appointment", "procedure", "diagnosis", "billing", "provider"],
        "core_metrics": ["patient_volume", "readmission_rate", "average_stay", "cost_per_procedure"],
        "core_patterns": ["readmission_risk", "staffing_gap", "billing_anomaly", "treatment_outcome"],
        "mandatory_considerations": ["hipaa_compliance", "patient_privacy", "clinical_protocols"],
        "risk_flags": ["readmission_risk", "billing_fraud", "staffing_shortage", "treatment_deviation"],
        "vocabulary": {
            "encounter": "appointment",
            "visit": "appointment",
            "claim": "billing",
            "chart": "patient"
        }
    },
    "saas": {
        "name": "SaaS",
        "core_entities": ["user", "subscription", "feature", "usage", "billing", "workspace","workspace"],
        "core_metrics": ["mrr", "arr", "churn_rate", "ltv", "cac", "dau", "mau"],
        "core_patterns": ["churn_prediction", "usage_spike", "downgrade_risk", "expansion_opportunity"],
        "mandatory_considerations": ["subscription_lifecycle", "trial_conversion", "feature_adoption"],
        "risk_flags": ["churn_risk", "payment_failure", "usage_decline", "support_overload"],
        "vocabulary": {
            "plan": "subscription",
            "seat": "user",
            "license": "subscription",
            "renewal": "subscription"
        }
    },
    "manufacturing": {
        "name": "Manufacturing",
        "core_entities": ["product", "machine", "order", "inventory", "quality_check", "supplier"],
        "core_metrics": ["production_rate", "defect_rate", "oee", "lead_time", "yield"],
        "core_patterns": ["equipment_failure", "quality_drift", "supply_disruption", "demand_spike"],
        "mandatory_considerations": ["safety_compliance", "quality_standards", "maintenance_schedule"],
        "risk_flags": ["equipment_failure", "quality_below_threshold", "supply_chain_risk"],
        "vocabulary": {
            "BOM": "product",
            "work_order": "order",
            "lot": "inventory",
            "scrap": "quality_check"
        }
    },
    "logistics": {
        "name": "Logistics / Supply Chain",
        "core_entities": ["shipment", "warehouse", "carrier", "order", "route", "inventory"],
        "core_metrics": ["delivery_time", "on_time_rate", "cost_per_shipment", "fill_rate"],
        "core_patterns": ["delivery_delay", "route_inefficiency", "capacity_bottleneck"],
        "mandatory_considerations": ["carrier_sla", "customs_compliance", "temperature_control"],
        "risk_flags": ["delivery_delay", "lost_shipment", "capacity_exceeded", "sla_breach"],
        "vocabulary": {
            "consignment": "shipment",
            "freight": "shipment",
            "depot": "warehouse",
            "DC": "warehouse"
        }
    }
}


class DomainExpertEngine(AgentEngine):
    """
    Domain Expert Builder Agent Engine

    Pipeline:
    1. Identify domain from instruction or template
    2. Load domain configuration
    3. Map domain entities to workspace schema
    4. Enrich intent with domain knowledge
    5. Apply domain constraints and safety guardrails
    6. Generate agent blueprint for target builder (Report/Analysis)
    7. Return enriched workflow for orchestration
    """

    def __init__(self):
        super().__init__(engine_type="domain", version="1.0")
        self.supported_domains = list(DOMAIN_CONFIGS.keys())

    async def create_agent(self, context: AgentContext) -> AgentWorkflow:
        """
        Create domain-expert agent through AI-guided workflow.

        This builder enriches user intent with domain knowledge,
        then produces a workflow that can be executed by Report or Analysis engines.
        """
        logger.info(f"Creating domain expert agent for: {context.user_input}")

        # Step 1: Detect domain
        domain_info = await self._detect_domain(context.user_input, context.schema_metadata)

        # Step 2: Load domain config
        domain_config = DOMAIN_CONFIGS.get(domain_info.get("domain", ""), {})

        # Step 3: Map domain entities to workspace schema
        entity_mapping = await self._map_domain_entities(
            domain_config,
            context.schema_metadata,
            context.user_input
        )

        # Step 4: Enrich intent with domain knowledge
        enriched_intent = await self._enrich_intent(
            context.user_input,
            domain_info,
            domain_config,
            entity_mapping,
            context.schema_metadata
        )

        # Step 5: Determine target builder
        target_builder = enriched_intent.get("target_builder", "report")

        # Step 6: Generate SQL based on enriched intent
        sql_query = await self._generate_domain_sql(
            enriched_intent,
            entity_mapping,
            context.schema_metadata
        )

        # Step 7: Generate explanation
        explanation = await self._generate_domain_explanation(
            enriched_intent,
            domain_config,
            entity_mapping
        )

        # Build workflow
        workflow = AgentWorkflow(
            intent=enriched_intent,
            sql_query=sql_query,
            validation_steps=[
                {"step": "domain_validation", "description": "Validate domain-specific logic"},
                {"step": "schema_match", "description": "Match entities to schema"},
                {"step": "safety_check", "description": "Safety and security checks"},
            ],
            explanation=explanation,
            metadata={
                "domain": domain_info.get("domain"),
                "domain_name": domain_config.get("name", "Unknown"),
                "target_builder": target_builder,
                "entity_mapping": entity_mapping,
                "domain_constraints": domain_config.get("mandatory_considerations", []),
                "risk_flags": domain_config.get("risk_flags", []),
                "confidence": domain_info.get("confidence", 0.0)
            }
        )

        logger.info(
            f"Domain expert agent created: domain={domain_info.get('domain')}, "
            f"target={target_builder}, confidence={domain_info.get('confidence')}"
        )
        return workflow

    async def execute_agent(
        self,
        workflow: AgentWorkflow,
        context: AgentContext
    ) -> AgentExecutionResult:
        """
        Execute domain expert agent with one LLM-correction retry on SQL errors.
        """
        from backend.utils.db_helpers import get_decrypted_db_config
        import time
        import re as _re

        logger.info("Executing domain expert agent")

        target_builder = "report"

        # Decrypt and validate the workspace DB config
        db_config_dict = get_decrypted_db_config(context.db_config)
        missing = [k for k in ("host", "database", "username", "password") if not db_config_dict.get(k)]
        if missing:
            err = (
                f"Workspace database not configured (missing: {', '.join(missing)}). "
                "Please add your database credentials in Developer → Database Connection."
            )
            logger.error(err)
            return AgentExecutionResult(
                success=False, workflow=workflow, error=err,
                execution_log={"steps": ["DB config missing"], "error": err}
            )

        max_attempts = 2  # original + 1 LLM-corrected retry
        last_error = None

        for attempt in range(1, max_attempts + 1):
            db_reader = await self._create_db_reader(db_config_dict)
            try:
                await db_reader.connect()
                start_time = time.time()
                result = await db_reader.execute_query(workflow.sql_query)
                execution_time = int((time.time() - start_time) * 1000)

                summary = await self._generate_domain_summary(
                    workflow.intent, workflow.metadata, result
                )

                # Convert rows to JSON-serializable types (e.g. Decimal -> float)
                rows_safe = self._make_json_safe_rows(result.rows)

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
                        "row_count": result.row_count,
                        "execution_time_ms": execution_time,
                        "domain": workflow.metadata.get("domain"),
                        "domain_insights": workflow.metadata.get("domain_constraints", [])
                    },
                    execution_log={
                        "steps": [
                            f"Domain: {workflow.metadata.get('domain_name')}",
                            f"Target builder: {target_builder}",
                            f"Executed query in {execution_time}ms",
                            f"Retrieved {result.row_count} rows"
                        ],
                        "sql": workflow.sql_query,
                        "entity_mapping": workflow.metadata.get("entity_mapping", {})
                    }
                )

            except Exception as e:
                last_error = str(e)
                logger.warning(f"Domain expert execution attempt {attempt} failed: {e}")

                if attempt < max_attempts:
                    # Try to fix the SQL using LLM before next attempt
                    logger.info("Attempting LLM SQL correction for domain agent...")
                    schema_summary = self._create_compact_schema_summary(context.schema_metadata or {})

                    error_lower = last_error.lower()

                    # Extract non-existent column from error for explicit prohibition
                    col_match = _re.search(
                        r'column [\w."]*?(\w+)["\s]* does not exist', last_error, _re.IGNORECASE
                    )
                    missing_col_hint = ""
                    if col_match:
                        missing_col = col_match.group(1)
                        missing_col_hint = (
                            f"\nCRITICAL: The column `{missing_col}` does NOT exist in the database. "
                            f"Do NOT use `{missing_col}` in the corrected query. "
                            f"Remove any JOIN or clause that references it.\n"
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
                    if _re.search(r'invalid input syntax for type [^:]+: "\{.+\}"', last_error, _re.DOTALL):
                        extra_hints += (
                            "\nIMPORTANT: The value being cast looks like a JSON/JSONB object (e.g. "
                            '{"value": \"...\", \"confidence\": ...}). '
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

                    fix_prompt = f"""
You are a SQL expert. Fix the following PostgreSQL query that failed.

Original SQL:
```sql
{workflow.sql_query}
```

Error: {last_error}
{missing_col_hint}{extra_hints}
Available Schema:
{schema_summary}

Instructions:
1. Fix the error. Do NOT use columns that don't exist in the schema above.
2. Only JOIN tables on actual FK columns visible in the schema.
3. If a JOIN requires a non-existent column, remove that JOIN entirely.
4. Return ONLY the corrected SQL, no explanations.

Corrected SQL:
"""
                    try:
                        fixed = await self._call_openai(fix_prompt, temperature=0.1)
                        fixed = fixed.strip()
                        for fence in ("```sql", "```"):
                            if fixed.startswith(fence):
                                fixed = fixed[len(fence):]
                        if fixed.endswith("```"):
                            fixed = fixed[:-3]
                        fixed = fixed.strip()
                        if fixed and fixed != workflow.sql_query:
                            workflow.sql_query = fixed
                            logger.info("Domain agent SQL updated with LLM correction")
                    except Exception as fix_err:
                        logger.error(f"LLM SQL correction failed: {fix_err}")

            finally:
                await db_reader.disconnect()

        logger.error(f"Domain expert execution failed after {max_attempts} attempts")
        return AgentExecutionResult(
            success=False,
            workflow=workflow,
            error=f"Execution failed after {max_attempts} attempts: {last_error}",
            execution_log={
                "steps": [f"Attempt {i+1}: Failed" for i in range(max_attempts)],
                "final_error": last_error
            }
        )

    # ========== Domain Detection ==========

    async def _detect_domain(
        self,
        user_input: str,
        schema_metadata: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Detect the business domain from instruction and schema."""
        schema_summary = self._create_compact_schema_summary(schema_metadata)

        prompt = f"""
You are a domain classification expert. Identify the business domain from the user's request and database schema.

User Request: "{user_input}"

Available Schema:
{schema_summary}

Available domains: {json.dumps(self.supported_domains)}

Provide JSON with:
1. domain: The detected domain (one of the available domains, or "general" if none match)
2. confidence: Float 0-1 indicating confidence
3. reasoning: Brief explanation
4. detected_entities: Business entities identified in the request

Response (JSON only):
"""
        response = await self._call_openai(prompt, temperature=0.2)
        try:
            return json.loads(self._strip_json_fences(response))
        except (json.JSONDecodeError, ValueError):
            logger.warning(f"Domain detection JSON parse failed, using fallback. Raw: {response[:200]}")
            return {
                "domain": "general",
                "confidence": 0.3,
                "reasoning": "Could not parse domain detection response",
                "detected_entities": []
            }

    # ========== Entity Mapping ==========

    async def _map_domain_entities(
        self,
        domain_config: Dict[str, Any],
        schema_metadata: Dict[str, Any],
        user_input: str
    ) -> Dict[str, Any]:
        """Map domain-specific entities to actual workspace schema tables/columns."""
        core_entities = domain_config.get("core_entities", [])
        vocabulary = domain_config.get("vocabulary", {})
        schema_summary = self._create_compact_schema_summary(schema_metadata)

        prompt = f"""
You are a schema mapping expert. Map business domain entities to actual database tables.

Domain Entities: {json.dumps(core_entities)}
Domain Vocabulary (aliases): {json.dumps(vocabulary)}
User Request: "{user_input}"

Available Schema:
{schema_summary}

CRITICAL: Only use table names and column names that are EXPLICITLY listed in the Available Schema above.
Do NOT invent or guess column names. If an entity has no matching table in the schema, add it to "unmapped_entities".

For each domain entity, find the best matching table and columns.
Provide JSON with:
{{
  "mappings": {{
    "entity_name": {{
      "table": "actual_table_name",
      "key_columns": ["col1", "col2"],
      "confidence": 0.0-1.0
    }}
  }},
  "unmapped_entities": ["entities with no match"],
  "overall_confidence": 0.0-1.0
}}

Response (JSON only):
"""
        response = await self._call_openai(prompt, temperature=0.2)
        try:
            return json.loads(self._strip_json_fences(response))
        except (json.JSONDecodeError, ValueError):
            logger.warning(f"Entity mapping JSON parse failed, using fallback. Raw: {response[:200]}")
            return {
                "mappings": {},
                "unmapped_entities": core_entities,
                "overall_confidence": 0.0
            }

    # ========== Intent Enrichment ==========

    async def _enrich_intent(
        self,
        user_input: str,
        domain_info: Dict[str, Any],
        domain_config: Dict[str, Any],
        entity_mapping: Dict[str, Any],
        schema_metadata: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Enrich the user's intent with domain-specific knowledge."""
        prompt = f"""
You are a domain expert for {domain_config.get('name', 'general business')}.

User Request: "{user_input}"

Domain Knowledge:
- Core Metrics: {json.dumps(domain_config.get('core_metrics', []))}
- Common Patterns: {json.dumps(domain_config.get('core_patterns', []))}
- Mandatory Considerations: {json.dumps(domain_config.get('mandatory_considerations', []))}
- Risk Flags: {json.dumps(domain_config.get('risk_flags', []))}

Entity Mapping: {json.dumps(entity_mapping.get('mappings', {}))}

Enrich the user's intent with domain expertise. Provide JSON:
{{
  "objective": "Clear business objective",
  "enriched_description": "Domain-enriched description of what to build",
  "target_builder": "report" or "analysis",
  "entities": ["list of entities to use"],
  "metrics": ["domain-relevant metrics"],
  "filters": ["any filtering conditions"],
  "domain_enrichments": ["domain-specific additions to the request"],
  "safety_guardrails": ["constraints to enforce"],
  "confidence": 0.0-1.0
}}

Response (JSON only):
"""
        response = await self._call_openai(prompt, temperature=0.3)
        try:
            return json.loads(self._strip_json_fences(response))
        except (json.JSONDecodeError, ValueError):
            logger.warning(f"Intent enrichment JSON parse failed, using fallback. Raw: {response[:200]}")
            return {
                "objective": user_input,
                "enriched_description": user_input,
                "target_builder": "report",
                "entities": [],
                "metrics": domain_config.get("core_metrics", []),
                "filters": [],
                "domain_enrichments": [],
                "safety_guardrails": domain_config.get("mandatory_considerations", []),
                "confidence": 0.3
            }

    # ========== SQL Generation ==========

    async def _generate_domain_sql(
        self,
        enriched_intent: Dict[str, Any],
        entity_mapping: Dict[str, Any],
        schema_metadata: Dict[str, Any]
    ) -> str:
        """Generate SQL using domain-enriched intent and entity mapping."""
        schema_summary = self._create_compact_schema_summary(schema_metadata)

        prompt = f"""
Generate an optimized PostgreSQL query based on the domain-enriched intent.

Enriched Intent:
{json.dumps(enriched_intent, indent=2)}

Entity Mapping (domain entity → actual table):
{json.dumps(entity_mapping.get('mappings', {}), indent=2)}

Full Schema:
{schema_summary}

Requirements:
1. Use actual table/column names from the entity mapping and Full Schema above
2. Only JOIN tables using FK relationships that are explicitly visible in the Full Schema (marked as FK or ->)
3. Do NOT invent join columns (e.g., tenant_id, customer_id) that are not listed in a table's columns in the schema
4. If two tables have no visible join path in the schema, do NOT join them — query only the table that has the data
5. Apply domain-specific filters and aggregations
6. Handle NULL values
7. DO NOT include LIMIT

CRITICAL: Every column and table name in the generated SQL must exist in the Full Schema shown above.
If a join would require a non-existent column, remove that join entirely.

Generate ONLY the SQL query:
"""
        sql = await self._call_openai(prompt, temperature=0.1)
        sql = sql.strip()
        if sql.startswith("```sql"):
            sql = sql[6:]
        elif sql.startswith("```"):
            sql = sql[3:]
        if sql.endswith("```"):
            sql = sql[:-3]
        return sql.strip()

    # ========== Explanation ==========

    async def _generate_domain_explanation(
        self,
        enriched_intent: Dict[str, Any],
        domain_config: Dict[str, Any],
        entity_mapping: Dict[str, Any]
    ) -> str:
        """Generate domain-aware explanation."""
        domain_name = domain_config.get("name", "general")
        objective = enriched_intent.get("objective", "")
        enrichments = enriched_intent.get("domain_enrichments", [])

        return (
            f"This {domain_name} agent analyzes: {objective}. "
            f"Domain enrichments applied: {', '.join(enrichments[:3]) if enrichments else 'standard analysis'}. "
            f"Mapped {len(entity_mapping.get('mappings', {}))} domain entities to your database schema."
        )

    async def _generate_domain_summary(
        self,
        intent: Dict[str, Any],
        metadata: Dict[str, Any],
        result: Any
    ) -> str:
        """Generate domain-contextual result summary."""
        prompt = f"""
Summarize these query results for a {metadata.get('domain_name', 'business')} professional.

Business Objective: {intent.get('objective')}
Domain: {metadata.get('domain_name')}
Results: {result.row_count} rows

Sample Data:
{json.dumps(result.rows[:3], indent=2, default=str)}

Provide a brief 2-3 sentence summary with domain-specific insights:
"""
        summary = await self._call_openai(prompt, temperature=0.5)
        return summary.strip()

    # ========== Utilities ==========

    async def _create_db_reader(self, db_config: Dict[str, Any]):
        """Create appropriate DB reader."""
        from backend.adapters.base import DBReaderConfig
        from backend.adapters.postgres import PostgresReader
        from backend.adapters.mysql import MySQLReader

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

    async def _call_openai(self, prompt: str, temperature: float = 0.3) -> str:
        """Call OpenAI API with error handling."""
        try:
            client = get_openai_client()
            response = await client.chat.completions.create(
                model=settings.openai_model,
                messages=[
                    {"role": "system", "content": "You are a domain expert AI assistant specializing in industry-specific data analysis. Always respond with valid JSON when asked."},
                    {"role": "user", "content": prompt}
                ],
                temperature=temperature,
                max_tokens=2000
            )
            return response.choices[0].message.content or ""
        except Exception as e:
            logger.error(f"OpenAI API call failed: {e}")
            raise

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

    def _create_compact_schema_summary(self, schema_metadata: Dict[str, Any]) -> str:
        """Create a compact schema summary for token optimization."""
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

        lines = []
        for entity_name, entity_info in list(all_entities.items())[:15]:
            columns = entity_info.get("columns", {})
            col_items = list(columns.items())[:12]
            col_parts = []
            fk_info = []

            for col_name, col_info in col_items:
                if isinstance(col_info, dict):
                    col_type = col_info.get("type", "?")
                    col_type = col_type.replace("character varying", "varchar").replace("timestamp without time zone", "ts")
                    if col_info.get("primary_key"):
                        col_parts.append(f"{col_name}({col_type},PK)")
                    elif col_info.get("foreign_key"):
                        fk = col_info["foreign_key"]
                        fk_info.append(f"{col_name}->{fk.get('references_table', '?')}.{fk.get('references_column', '?')}")
                        col_parts.append(f"{col_name}({col_type},FK)")
                    else:
                        col_parts.append(f"{col_name}({col_type})")
                else:
                    col_parts.append(f"{col_name}(?)")

            line = f"* {entity_name}: {', '.join(col_parts)}"
            if fk_info:
                line += f"\n  -> FKs: {', '.join(fk_info)}"

            # Include user-defined relationships for this entity
            user_rels = schema_metadata.get("_user_relationships", [])
            user_rel_strs = [
                f"{r['from_column']}->{r['to_table']}.{r['to_column']}"
                for r in user_rels
                if r.get("from_table") == entity_name
            ]
            if user_rel_strs:
                line += f"\n  -> User-defined FK: {', '.join(user_rel_strs)}"

            lines.append(line)

        return "\n".join(lines)

    @staticmethod
    def get_supported_domains() -> List[Dict[str, Any]]:
        """Return list of supported domains with descriptions."""
        return [
            {"id": key, "name": val["name"], "entities": val["core_entities"]}  
            for key, val in DOMAIN_CONFIGS.items()
        ]


# Create an alias for DomainExpertAgent to match the expected import
DomainExpertAgent = DomainExpertEngine
