from sqlalchemy import create_engine, inspect, text
import asyncio
from typing import Dict, List
import logging

logger = logging.getLogger(__name__)

class UniversalViewSchemaDiscovery:
    def __init__(self):
        self.view_registry = {}  # {db_id: {view_name: view_info}}
        self.tenant_view_mappings = {}  # {db_id: {tenant_column: column_name}}
    
    async def discover_view_schema(self, db_id: str, connection_url: str) -> Dict:
        """
        Discover ONLY view schemas from any database
        STRICT VIEW-ONLY APPROACH - NO TABLE ACCESS
        """
        logger.info(f"🔍 Discovering view schema for database: {db_id}")
        
        engine = create_engine(connection_url)
        inspector = inspect(engine)
        
        view_schema = {
            "views": {},
            "tenant_patterns": {},
            "business_entities": {},
            "database_type": self._detect_database_type(connection_url)
        }
        
        # ONLY discover views (never tables) - STRICT VIEW-ONLY POLICY
        try:
            view_names = inspector.get_view_names()
            logger.info(f"📊 Found {len(view_names)} views")
            
            for view_name in view_names:
                logger.info(f"  👁  Analyzing view: {view_name}")
                
                # Get view columns
                columns = inspector.get_columns(view_name)
                
                # Analyze view structure
                view_info = await self._analyze_view_structure(view_name, columns, engine)
                
                view_schema["views"][view_name] = view_info
                
                # Detect tenant columns in views
                tenant_column = self._detect_tenant_column_in_view(view_name, columns)
                if tenant_column:
                    view_schema["tenant_patterns"][view_name] = tenant_column
                
                # Map to business entities
                business_entity = self._map_view_to_business_entity(view_name, view_info)
                view_schema["business_entities"][view_name] = business_entity
                
        except Exception as e:
            logger.error(f"⚠️  Error discovering views: {e}")
            # Try alternative method for views
            view_schema = await self._discover_views_alternative(engine)
        
        # Store in registry
        self.view_registry[db_id] = view_schema
        logger.info(f"✅ View schema discovery complete for {db_id}")
        return view_schema
    
    async def _analyze_view_structure(self, view_name: str, columns: List, engine) -> Dict:
        """Analyze individual view structure - VIEW ONLY"""
        # Get sample data to understand data patterns
        sample_query = f"SELECT * FROM {view_name} LIMIT 3"
        sample_data = []
        
        try:
            with engine.connect() as conn:
                result = conn.execute(text(sample_query))
                sample_data = [dict(row) for row in result]
        except Exception as e:
            logger.warning(f"  ⚠️  Could not sample data from {view_name}: {e}")
        
        # Analyze column patterns
        column_analysis = {}
        for column in columns:
            column_analysis[column["name"]] = {
                "type": str(column["type"]),
                "nullable": column["nullable"],
                "sample_values": self._get_sample_values(column["name"], sample_data),
                "business_meaning": self._infer_column_business_meaning(column["name"], column["type"])
            }
        
        return {
            "name": view_name,
            "columns": column_analysis,
            "row_count_estimate": await self._estimate_view_size(view_name, engine),
            "sample_data": sample_data,
            "primary_keys": self._identify_view_keys(columns)
        }
    
    def _detect_tenant_column_in_view(self, view_name: str, columns: List) -> str:
        """Detect tenant isolation column in view - VIEW ONLY"""
        # TEMPORARILY DISABLED - No tenant filtering for now
        # tenant_patterns = [
        #     "tenant_id", "org_id", "company_id", "client_id", 
        #     "account_id", "business_id", "workspace_id", "customer_id"
        # ]
        # 
        # for column in columns:
        #     col_name = column["name"].lower()
        #     if any(pattern in col_name for pattern in tenant_patterns):
        #         return column["name"]
        
        return None  # No tenant filtering for now
    
    def _map_view_to_business_entity(self, view_name: str, view_info: Dict) -> Dict:
        """Map view to business entity concept - VIEW BASED"""
        # Remove common prefixes/suffixes to get base entity name
        clean_name = self._clean_view_name(view_name)
        
        # Map to business concepts
        business_mapping = {
            "customer": ["customer", "client", "user", "account", "contact"],
            "order": ["order", "purchase", "sale", "transaction", "booking"],
            "product": ["product", "item", "inventory", "sku", "service"],
            "invoice": ["invoice", "bill", "charge", "statement", "receipt"],
            "employee": ["employee", "staff", "worker", "team_member", "personnel"],
            "location": ["location", "branch", "store", "office", "site", "facility"]
        }
        
        entity_type = "general"
        confidence = 0.1
        for business_type, patterns in business_mapping.items():
            for pattern in patterns:
                if pattern in clean_name.lower():
                    entity_type = business_type
                    confidence = 0.9
                    break
            if confidence > 0.5:
                break
        
        return {
            "entity_name": clean_name,
            "business_type": entity_type,
            "confidence": confidence,
            "view_name": view_name,
            "primary_fields": self._identify_primary_fields(view_info["columns"]),
            "searchable_fields": self._identify_searchable_fields(view_info["columns"])
        }
    
    # Helper methods
    def _detect_database_type(self, connection_url: str) -> str:
        if "postgresql" in connection_url:
            return "postgresql"
        elif "mysql" in connection_url:
            return "mysql"
        elif "sqlite" in connection_url:
            return "sqlite"
        else:
            return "generic"
    
    def _get_sample_values(self, column_name: str, sample_data: List) -> List:
        values = []
        for row in sample_data:
            if column_name in row and row[column_name] is not None:
                values.append(str(row[column_name]))
        return list(set(values))[:5]  # Unique values, max 5
    
    def _infer_column_business_meaning(self, column_name: str, column_type: str) -> str:
        name_lower = column_name.lower()
        type_str = str(column_type).lower()
        
        # Date/time columns
        if any(keyword in name_lower for keyword in ["date", "time", "created", "modified"]):
            return "temporal"
        
        # Monetary columns
        if any(keyword in name_lower for keyword in ["amount", "price", "cost", "total", "balance"]) and "numeric" in type_str:
            return "monetary"
        
        # Identifier columns
        if any(keyword in name_lower for keyword in ["id", "code", "number"]) and "int" in type_str:
            return "identifier"
        
        # Text columns
        if "varchar" in type_str or "text" in type_str:
            return "textual"
        
        return "general"
    
    async def _estimate_view_size(self, view_name: str, engine) -> int:
        try:
            count_query = f"SELECT COUNT(*) FROM {view_name}"
            with engine.connect() as conn:
                result = conn.execute(text(count_query))
                return result.fetchone()[0]
        except:
            return 0
    
    def _identify_view_keys(self, columns: List) -> List:
        keys = []
        for col in columns:
            if col.get("primary_key", False):
                keys.append(col["name"])
        return keys
    
    def _identify_primary_fields(self, columns: Dict) -> List:
        primary_indicators = ["name", "title", "description", "label", "display"]
        primary_fields = []
        
        for col_name, col_info in columns.items():
            col_lower = col_name.lower()
            if any(indicator in col_lower for indicator in primary_indicators):
                primary_fields.append(col_name)
        
        return primary_fields[:3]  # Return top 3
    
    def _identify_searchable_fields(self, columns: Dict) -> List:
        searchable_types = ["textual", "identifier"]
        searchable_fields = []
        
        for col_name, col_info in columns.items():
            if col_info["business_meaning"] in searchable_types:
                searchable_fields.append(col_name)
        
        return searchable_fields
    
    def _clean_view_name(self, view_name: str) -> str:
        # Remove common prefixes and suffixes
        clean_name = view_name
        prefixes = ["vw_", "view_", "tbl_", "dim_", "fact_"]
        suffixes = ["_view", "_vw", "_dim", "_fact"]
        
        for prefix in prefixes:
            if clean_name.lower().startswith(prefix):
                clean_name = clean_name[len(prefix):]
                break
        
        for suffix in suffixes:
            if clean_name.lower().endswith(suffix):
                clean_name = clean_name[:-len(suffix)]
                break
        
        return clean_name.title()
    
    async def _discover_views_alternative(self, engine) -> Dict:
        """Alternative method to discover views when standard method fails"""
        # Try querying information schema directly
        try:
            if "postgresql" in str(engine.url):
                query = """
                SELECT table_name FROM information_schema.views 
                WHERE table_schema = 'public'
                """
            elif "mysql" in str(engine.url):
                query = """
                SELECT table_name FROM information_schema.views 
                WHERE table_schema = DATABASE()
                """
            else:
                query = """
                SELECT name FROM sqlite_master 
                WHERE type = 'view'
                """
            
            with engine.connect() as conn:
                result = conn.execute(text(query))
                view_names = [row[0] for row in result]
                
                view_schema = {"views": {}, "tenant_patterns": {}, "business_entities": {}}
                
                for view_name in view_names:
                    try:
                        columns = []
                        # Get column info
                        col_query = f"SELECT * FROM {view_name} LIMIT 0"
                        with engine.connect() as col_conn:
                            result = col_conn.execute(text(col_query))
                            columns = [{"name": key, "type": type(val), "nullable": True} 
                                     for key, val in result.fetchone()._asdict().items()]
                        
                        view_info = await self._analyze_view_structure(view_name, columns, engine)
                        view_schema["views"][view_name] = view_info
                        view_schema["business_entities"][view_name] = self._map_view_to_business_entity(view_name, view_info)
                        
                    except Exception as e:
                        logger.warning(f"Could not analyze view {view_name}: {e}")
                
                return view_schema
                
        except Exception as e:
            logger.error(f"Alternative view discovery failed: {e}")
            return {"views": {}, "tenant_patterns": {}, "business_entities": {}}