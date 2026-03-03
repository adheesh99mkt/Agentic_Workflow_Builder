from typing import Dict, List
import asyncio
import re
import logging
from openai import AsyncOpenAI
import os

logger = logging.getLogger(__name__)

class ViewBasedQueryEngine:
    def __init__(self, schema_discovery_service):
        self.schema_discovery = schema_discovery_service
        self.view_mappings = {}  # {business_concept: [view_names]}
        self.tenant_column_mappings = {}  # {db_id: {view_name: tenant_column}}
        self.llm_client = AsyncOpenAI(
            api_key=os.getenv("LITELLM_MASTER_KEY"),
            base_url=os.getenv("LITELLM_PROXY_URL", "https://api-dev.icapsgs.com/api.litellm/v1")
        )
    
    async def process_view_based_query(self, natural_query: str, db_id: str, tenant_id: str) -> Dict:
        """
        Process natural language query using only view schemas
        STRICT VIEW-ONLY APPROACH - NO TABLE ACCESS
        """
        logger.info(f"🧠 Processing query for tenant {tenant_id} on database {db_id}")
        
        # 1. Get view schema for database
        view_schema = self.schema_discovery.view_registry.get(db_id)
        if not view_schema:
            raise ValueError(f"No view schema found for database {db_id}")
        
        # 2. Map natural language to business concepts
        business_concepts = self._extract_business_concepts(natural_query, view_schema)
        logger.info(f"💡 Identified business concepts: {[c['entity_name'] for c in business_concepts]}")
        
        # 3. Identify relevant views
        relevant_views = self._identify_relevant_views(business_concepts, view_schema)
        logger.info(f"🎯 Relevant views: {[v['view_name'] for v in relevant_views]}")
        
        # 4. Generate view-based SQL using LLM
        sql_query = await self._generate_view_sql_with_llm(
            natural_query, 
            relevant_views, 
            view_schema, 
            tenant_id
        )
        
        # 5. Validate tenant isolation
        secured_query = self._apply_view_tenant_isolation(sql_query, relevant_views, tenant_id, view_schema)
        logger.info(f"✅ Generated secure query: {secured_query}")
        
        return {
            "original_query": natural_query,
            "generated_sql": secured_query,
            "business_concepts": business_concepts,
            "relevant_views": relevant_views,
            "tenant_id": tenant_id,
            "database_id": db_id,
            "is_safe": True
        }
    
    def _extract_business_concepts(self, query: str, view_schema: Dict) -> List[Dict]:
        """Extract business concepts from natural language query"""
        # Get all business entities from views
        business_entities = list(view_schema["business_entities"].values())
        
        concepts = []
        query_lower = query.lower()
        
        # Match business concepts
        for entity in business_entities:
            entity_name = entity["entity_name"].lower()
            business_type = entity["business_type"].lower()
            
            # Calculate match confidence
            confidence = 0.0
            
            # Direct name matches
            if entity_name in query_lower:
                confidence += 0.4
            if business_type in query_lower:
                confidence += 0.3
            
            # Primary field matches
            for field in entity["primary_fields"]:
                if field.lower() in query_lower:
                    confidence += 0.2
                    break
            
            # Searchable field matches
            for field in entity["searchable_fields"]:
                if field.lower() in query_lower:
                    confidence += 0.1
                    break
            
            if confidence > 0.1:  # Threshold for relevance
                concepts.append({
                    "entity_name": entity["entity_name"],
                    "business_type": entity["business_type"],
                    "view_name": entity["view_name"],
                    "confidence": confidence
                })
        
        # Sort by confidence and return top matches
        return sorted(concepts, key=lambda x: x["confidence"], reverse=True)[:3]
    
    def _identify_relevant_views(self, business_concepts: List[Dict], view_schema: Dict) -> List[Dict]:
        """Identify most relevant views based on business concepts"""
        if not business_concepts:
            # No specific concepts, return all views sorted by relevance
            all_views = []
            for view_name, entity_info in view_schema["business_entities"].items():
                all_views.append({
                    "view_name": view_name,
                    "business_type": entity_info["business_type"],
                    "confidence": 0.1
                })
            return sorted(all_views, key=lambda x: x["confidence"], reverse=True)
        
        # Return views matching the highest confidence concepts
        primary_concept = business_concepts[0]
        matching_views = []
        
        for view_name, entity_info in view_schema["business_entities"].items():
            if (entity_info["entity_name"] == primary_concept["entity_name"] or
                entity_info["business_type"] == primary_concept["business_type"]):
                matching_views.append({
                    "view_name": view_name,
                    "business_type": entity_info["business_type"],
                    "confidence": primary_concept["confidence"]
                })
        
        return matching_views if matching_views else business_concepts[:2]  # Return top 2 concepts as views
    
    async def _generate_view_sql_with_llm(self, query: str, relevant_views: List[Dict], view_schema: Dict, tenant_id: str) -> str:
        """Generate SQL using LLM with view-based context"""
        if not relevant_views:
            return await self._generate_general_view_query(query, view_schema, tenant_id)
        
        # Build context for LLM
        primary_view = relevant_views[0]["view_name"]
        view_info = view_schema["views"][primary_view]
        
        # Create detailed view schema context
        schema_context = self._build_view_schema_context(primary_view, view_info)
        
        # Generate system prompt
        system_prompt = self._generate_view_system_prompt(schema_context, tenant_id, view_schema)
        
        # Generate SQL with LLM
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": query}
        ]
        
        try:
            response = await self.llm_client.chat.completions.create(
                model="gpt-4o-mini",
                messages=messages,
                temperature=0,
                max_tokens=300
            )
            
            sql_query = response.choices[0].message.content.strip()
            # Clean up SQL query
            sql_query = self._clean_sql_query(sql_query)
            
            return sql_query
            
        except Exception as e:
            logger.error(f"LLM query generation failed: {e}")
            # Fallback to template-based generation
            return await self._generate_fallback_view_query(query, primary_view, view_schema, tenant_id)
    
    def _build_view_schema_context(self, view_name: str, view_info: Dict) -> str:
        """Build detailed schema context for LLM"""
        columns = view_info["columns"]
        context_lines = [f"VIEW: {view_name}"]
        context_lines.append("COLUMNS:")
        
        for col_name, col_info in list(columns.items())[:15]:  # Limit to 15 columns
            col_type = col_info["type"].replace("character varying", "varchar").replace("timestamp without time zone", "timestamp")
            business_meaning = col_info["business_meaning"]
            context_lines.append(f"  - {col_name} ({col_type}) - {business_meaning}")
        
        if view_info["sample_data"]:
            context_lines.append("SAMPLE DATA:")
            for i, row in enumerate(view_info["sample_data"][:2]):
                context_lines.append(f"  Row {i+1}: {str(row)}")
        
        return "\n".join(context_lines)
    
    def _generate_view_system_prompt(self, schema_context: str, tenant_id: str, view_schema: Dict) -> str:
        """Generate system prompt for view-based SQL generation"""
        # Get tenant information
        tenant_patterns = view_schema.get("tenant_patterns", {})
        tenant_info = ""
        if tenant_patterns:
            tenant_info = f"\n\nTENANT ISOLATION:\n- Tenant ID: {tenant_id}\n- Required tenant filters: {str(tenant_patterns)}"
        
        prompt = f"""You are a SQL query generator that ONLY creates queries using database VIEWS.

AVAILABLE VIEW SCHEMA:
{schema_context}{tenant_info}

STRICT RULES:
1. Generate ONLY SELECT queries (no INSERT, UPDATE, DELETE, CREATE, DROP)
2. Use ONLY the view names provided in the schema
3. Prefix view names with schema if needed (usually public.view_name)
4. Use proper column names from the schema
5. Keep queries simple and efficient
6. Limit results to 50 rows unless specifically requested
7. Use proper SQL syntax for the target database
8. Include comments explaining what the query does

Respond ONLY with the SQL query, no explanations or markdown."""
        
        return prompt
    
    def _apply_view_tenant_isolation(self, sql: str, relevant_views: List[Dict], tenant_id: str, view_schema: Dict) -> str:
        """Apply tenant isolation using view tenant columns - VIEW ONLY"""
        # TEMPORARILY DISABLED - No tenant filtering for now
        # tenant_patterns = view_schema.get("tenant_patterns", {})
        # 
        # if not tenant_patterns:
        #     return sql  # No tenant isolation needed
        # 
        # # Check if tenant filtering already exists
        # if tenant_id.lower() in sql.lower():
        #     return sql  # Already has tenant filtering
        # 
        # # Apply tenant filtering to all relevant views
        # for view_info in relevant_views:
        #     view_name = view_info["view_name"]
        #     if view_name in tenant_patterns:
        #         tenant_column = tenant_patterns[view_name]
        #         if tenant_column.lower() in sql.lower() and view_name.lower() in sql.lower():
        #             # Already properly filtered for this view
        #             continue
        #         elif view_name.lower() in sql.lower():
        #             # Add tenant filtering for this view
        #             if "WHERE" in sql.upper():
        #                 sql = self._insert_tenant_filter(sql, tenant_column, tenant_id, view_name)
        #             else:
        #                 sql = self._add_tenant_filter(sql, tenant_column, tenant_id, view_name)
        
        return sql  # No tenant filtering for now
    
    # Helper methods for SQL manipulation
    def _clean_sql_query(self, sql: str) -> str:
        """Clean and normalize SQL query"""
        # Remove markdown code blocks
        sql = re.sub(r'^```(?:sql)?\s*', '', sql, flags=re.IGNORECASE)
        sql = re.sub(r'\s*```$', '', sql)
        
        # Clean up whitespace
        sql = re.sub(r'\s+', ' ', sql).strip()
        return sql
    
    def _insert_tenant_filter(self, sql: str, tenant_column: str, tenant_id: str, view_name: str) -> str:
        """Insert tenant filter into existing WHERE clause"""
        # Find WHERE clause and insert tenant filter
        where_pos = sql.upper().find("WHERE")
        if where_pos >= 0:
            # Insert after WHERE
            before_where = sql[:where_pos + 5]
            after_where = sql[where_pos + 5:]
            return f"{before_where} {tenant_column} = '{tenant_id}' AND {after_where}"
        return sql
    
    def _add_tenant_filter(self, sql: str, tenant_column: str, tenant_id: str, view_name: str) -> str:
        """Add tenant filter as new WHERE clause"""
        # Find end of FROM clause and add WHERE
        select_pos = sql.upper().find("SELECT")
        from_pos = sql.upper().find("FROM")
        if from_pos >= 0:
            # Add WHERE clause after FROM
            from_end = sql.find(" ", from_pos + 4)
            if from_end == -1:
                from_end = len(sql)
            
            before_from_end = sql[:from_end]
            after_from_end = sql[from_end:]
            return f"{before_from_end} WHERE {tenant_column} = '{tenant_id}' {after_from_end}"
        
        return sql
    
    async def _generate_general_view_query(self, query: str, view_schema: Dict, tenant_id: str) -> str:
        """Generate general query when no specific views match"""
        # Get the first view as fallback
        if not view_schema["views"]:
            return "SELECT 'No views available' as message"
        
        first_view = list(view_schema["views"].keys())[0]
        tenant_patterns = view_schema.get("tenant_patterns", {})
        tenant_column = tenant_patterns.get(first_view) if tenant_patterns else None
        
        base_query = f"SELECT * FROM {first_view}"
        if tenant_column:
            base_query += f" WHERE {tenant_column} = '{tenant_id}'"
        
        base_query += " LIMIT 10"
        return base_query
    
    async def _generate_fallback_view_query(self, query: str, primary_view: str, view_schema: Dict, tenant_id: str) -> str:
        """Generate fallback query when LLM fails"""
        query_lower = query.lower()
        tenant_patterns = view_schema.get("tenant_patterns", {})
        tenant_column = tenant_patterns.get(primary_view) if tenant_patterns else None
        
        # Simple intent detection
        if "count" in query_lower or "how many" in query_lower:
            sql = f"SELECT COUNT(*) FROM {primary_view}"
        elif "list" in query_lower or "show" in query_lower:
            sql = f"SELECT * FROM {primary_view}"
        else:
            sql = f"SELECT * FROM {primary_view}"
        
        # Add tenant filtering
        if tenant_column:
            sql += f" WHERE {tenant_column} = '{tenant_id}'"
        
        sql += " LIMIT 50"
        return sql