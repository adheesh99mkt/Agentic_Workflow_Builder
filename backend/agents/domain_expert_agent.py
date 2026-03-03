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

        # Step 6: Generate SQL using SmartSqlBuilder (views-only, JOIN-aware, LIMIT 10)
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
            f"SmartSqlBuilder (domain): main_view='{_main_view}', "
            f"joins={_sql_result.get('join_count', 0)}"
        )

        # Fallback to domain SQL generator if SmartSqlBuilder fails
        if not _sql_result.get("success") or sql_query.strip().upper().startswith("SELECT 1"):
            sql_query = await self._generate_domain_sql(
                enriched_intent, entity_mapping, context.schema_metadata
            )
            logger.info("Domain SQL generator fallback used")

        # Validate + auto-fix via QueryValidator
        _sql_validated = False
        try:
            sql_query, _sql_validated, _ = await _asyncio.wait_for(
                _qv.validate_and_fix(sql_query, context.schema_metadata),
                timeout=25.0,
            )
            logger.info(f"QueryValidator (domain): valid={_sql_validated}")
        except _asyncio.TimeoutError:
            logger.warning("QueryValidator timed out — proceeding")
        except Exception as _qve:
            logger.warning(f"QueryValidator error (non-blocking): {_qve}")

        # Step 7: Generate explanation
        explanation = await self._generate_domain_explanation(
            enriched_intent,
            domain_config,
            entity_mapping
        )

        # Build rich workflow metadata
        _rich_metadata = _RWB().build(
            user_input=context.user_input,
            engine_type="domain_expert",
            sql_query=sql_query,
            main_view=_main_view,
            joined_views=_joined_views,
            columns_used=_columns_used,
            schema_metadata=context.schema_metadata,
            agent_name=context.user_input[:60],
            validated=_sql_validated,
        )
        # Merge domain-specific fields
        _rich_metadata["domain"] = domain_info.get("domain")
        _rich_metadata["domain_name"] = domain_config.get("name", "Unknown")
        _rich_metadata["target_builder"] = target_builder
        _rich_metadata["entity_mapping"] = entity_mapping
        _rich_metadata["domain_constraints"] = domain_config.get("mandatory_considerations", [])
        _rich_metadata["risk_flags"] = domain_config.get("risk_flags", [])
        _rich_metadata["confidence"] = domain_info.get("confidence", 0.0)
        _rich_metadata["chart_suggestions"] = _rich_metadata.get("visualization", {}).get(
            "chart_preferences", []
        )

        # Build workflow
        workflow = AgentWorkflow(
            intent=enriched_intent,
            sql_query=sql_query,
            validation_steps=[
                {"step": "smart_sql", "description": "SmartSqlBuilder: JOIN-aware, views-only, LIMIT 10"},
                {"step": "mcp_validation", "description": "Test-executed via icap-postgres-mcp"},
                {"step": "domain_validation", "description": "Domain-specific logic and safety checks"},
            ],
            explanation=explanation,
            metadata=_rich_metadata,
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

        # Detect placeholder SQL from template agents and regenerate via icap-mcp
        _placeholder_sql = (workflow.sql_query or "").strip()
        if not _placeholder_sql or _placeholder_sql.upper() in ("SELECT 1", "SELECT 1;", "SELECT 1 -- NO SCHEMA AVAILABLE, PLEASE CONNECT DATABASE"):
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
                # Optionally try to regenerate via LLM here if needed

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
                    logger.info(f"Domain query executed via icap-postgres-mcp — {result.row_count} rows")
                except Exception as _mcp_err:
                    logger.warning(f"icap-postgres-mcp execution failed, falling back to direct DB: {_mcp_err}")
                    await db_reader.connect()
                    result = await db_reader.execute_query(workflow.sql_query)
                execution_time = int((time.time() - start_time) * 1000)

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
                    "engine_type": "domain_expert",
                    "intent_objective": str(workflow.intent.get("objective", "")),
                    "domain": workflow.metadata.get("domain", "general"),
                    "domain_name": workflow.metadata.get("domain_name", ""),
                }
                _prompts = (workflow.metadata or {}).get("prompts", {})
                _chart_prefs = (workflow.metadata or {}).get("visualization", {}).get(
                    "chart_preferences", []
                )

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

                # Chart data via shared VisualChartGeneratorService
                chart_data = _svc.chart_generator.build_chart_data(
                    chart_preferences=_chart_prefs,
                    columns=display_cols,
                    rows=display_rows,
                )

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
                            f"Retrieved {result.row_count} rows",
                            f"Generated {len(insights)} insights",
                            f"Built {len(chart_data)} charts",
                        ],
                        "sql": workflow.sql_query,
                        "entity_mapping": workflow.metadata.get("entity_mapping", {})
                    }
                )

            except Exception as e:
                last_error = str(e)
                logger.warning(f"Domain expert execution attempt {attempt} failed: {e}")

                if attempt < max_attempts:
                    logger.info("Attempting LLM SQL correction for domain agent...")
                    schema_summary = self._create_compact_schema_summary(context.schema_metadata or {})

                    error_lower = last_error.lower()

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

                    extra_hints = ""
                    if 'invalid input syntax for type timestamp: ""' in error_lower:
                        extra_hints += (
                            "\nIMPORTANT: Use NULLIF(column, '')::timestamp for empty-string timestamp casts.\n"
                        )
                    if "invalid input syntax for type numeric" in error_lower:
                        extra_hints += (
                            "\nIMPORTANT: Use NULLIF(column, '')::numeric for empty-string numeric casts.\n"
                        )
                    if _re.search(r'invalid input syntax for type [^:]+: "\{.+\}"', last_error, _re.DOTALL):
                        extra_hints += (
                            "\nIMPORTANT: A JSONB object is being cast to a scalar — extract with column->>'value' first.\n"
                        )
                    if "invalid input value for enum" in error_lower or "enum" in error_lower:
                        extra_hints += (
                            "\nIMPORTANT: Use exact case-sensitive enum literals; do not invent new values.\n"
                        )

                    fix_prompt = f"""Fix this PostgreSQL query that failed.

Original SQL:
```sql
{workflow.sql_query}
```

Error: {last_error}
{missing_col_hint}{extra_hints}
Available Schema:
{schema_summary}

Return ONLY the corrected SQL, no explanations.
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

    def _build_chart_data(
        self,
        chart_preferences: List[Dict[str, Any]],
        columns: List[str],
        rows: List[List],
    ) -> List[Dict[str, Any]]:
        """Transform query result rows into Recharts-compatible chart data."""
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

    def _create_compact_schema_summary(self, schema_metadata: Dict[str, Any]) -> str:
        """Create a compact schema summary for token optimization."""
        if not schema_metadata or not isinstance(schema_metadata, dict):
            return "No schema available"

        views = schema_metadata.get("views", {})
        
        # VIEWS ONLY (NOT TABLES) - Strict view-only access
        all_entities = {}
        all_entities.update(views)  # Views only - no tables
        
        if not all_entities:
            return "No views available"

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
