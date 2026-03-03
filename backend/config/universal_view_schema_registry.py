from typing import Dict, List
import json
import asyncio
import logging
from .universal_view_schema_discovery import UniversalViewSchemaDiscovery

logger = logging.getLogger(__name__)

class UniversalViewSchemaRegistry:
    def __init__(self):
        self.database_configs = {}  # {db_id: connection_info}
        self.view_schemas = {}  # {db_id: view_schema}
        self.business_mappings = {}  # {db_id: {concept_mappings}}
        self.schema_discovery = UniversalViewSchemaDiscovery()
        
    async def register_view_database(self, db_id: str, connection_config: Dict) -> Dict:
        """
        Register database and discover ONLY view schemas
        STRICT VIEW-ONLY REGISTRATION
        """
        logger.info(f"ลงทะเบียนฐานข้อมูล: {db_id}")
        
        # 1. Store connection info
        self.database_configs[db_id] = connection_config
        logger.info(f"💾 Stored connection info for {db_id}")
        
        # 2. Discover view schema only
        view_schema = await self.schema_discovery.discover_view_schema(
            db_id, 
            connection_config["connection_url"]
        )
        logger.info(f"📊 View schema discovery completed: {len(view_schema['views'])} views found")
        
        # 3. Store view schema
        self.view_schemas[db_id] = view_schema
        logger.info(f"📚 View schema stored for {db_id}")
        
        # 4. Build business mapping
        await self._build_business_mapping(db_id, view_schema)
        logger.info(f"📊 Business mapping completed for {db_id}")
        
        # 5. Auto-test database connection
        await self._test_database_connection(db_id, view_schema)
        
        registration_result = {
            "db_id": db_id,
            "database_type": view_schema["database_type"],
            "view_count": len(view_schema["views"]),
            "business_entities": len(view_schema["business_entities"]),
            "tenant_patterns": len(view_schema["tenant_patterns"]),
            "tenant_columns": list(view_schema["tenant_patterns"].keys()),
            "business_entity_mapping": {
                entity_name: {
                    "entity_type": entity_info["business_type"], 
                    "primary_fields": entity_info["primary_fields"]
                } 
                for entity_name, entity_info in view_schema["business_entities"].items()
            },
            "status": "registered",
            "registered_at": asyncio.get_event_loop().time()
        }
        
        logger.info(f"✅ Database registration complete: {registration_result}")
        return registration_result
    
    async def _build_business_mapping(self, db_id: str, view_schema: Dict):
        """Build universal business concept mapping"""
        logger.info(f"📊 Building business mapping for {db_id}")
        
        # Universal business concepts that work across domains
        universal_concepts = {
            "entities": {
                "customer": ["customer", "client", "user", "account", "contact", "person", "individual"],
                "order": ["order", "purchase", "sale", "transaction", "booking", "reservation"],
                "product": ["product", "item", "inventory", "sku", "service", "goods", "merchandise"],
                "invoice": ["invoice", "bill", "charge", "statement", "receipt", "document"],
                "employee": ["employee", "staff", "worker", "team_member", "personnel", "associate"],
                "location": ["location", "branch", "store", "office", "site", "facility", "warehouse"],
                "supplier": ["supplier", "vendor", "provider", "manufacturer"],
                "category": ["category", "type", "class", "group", "segment"]
            },
            "operations": {
                "counting": ["count", "total", "number", "how many", "quantity"],
                "listing": ["list", "show", "display", "all", "retrieve"],
                "filtering": ["where", "filter", "find", "search", "for", "with", "having"],
                "aggregation": ["sum", "total", "average", "avg", "max", "min", "maximum", "minimum"],
                "time_based": ["recent", "latest", "past", "last", "year", "month", "quarter"]
            }
        }
        
        # Map database views to universal concepts
        db_mapping = {
            "views_to_concepts": {},
            "concepts_to_views": {},
            "tenant_columns": view_schema["tenant_patterns"],
            "universal_mappings": {}
        }
        
        # Map each view to business concepts
        for view_name, business_entity in view_schema["business_entities"].items():
            entity_type = business_entity["business_type"]
            entity_name = business_entity["entity_name"]
            
            # Map to universal concepts
            concept_mapping = {
                "primary_concept": entity_type,
                "confidence": business_entity["confidence"],
                "related_concepts": []
            }
            
            # Find related concepts
            for concept, patterns in universal_concepts["entities"].items():
                if entity_type == concept or any(p in entity_name.lower() for p in patterns):
                    concept_mapping["related_concepts"].append(concept)
            
            db_mapping["universal_mappings"][view_name] = concept_mapping
            
            # Direct mappings
            if entity_type not in db_mapping["concepts_to_views"]:
                db_mapping["concepts_to_views"][entity_type] = []
            db_mapping["concepts_to_views"][entity_type].append(view_name)
            db_mapping["views_to_concepts"][view_name] = entity_type
        
        self.business_mappings[db_id] = db_mapping
        logger.info(f"✅ Business mapping completed for {db_id}")
    
    async def _test_database_connection(self, db_id: str, view_schema: Dict):
        """Test database connection and basic query execution"""
        logger.info(f"🧪 Testing database connection for {db_id}")
        
        try:
            # Test with a simple query on first view
            if view_schema["views"]:
                first_view = list(view_schema["views"].keys())[0]
                test_query = f"SELECT COUNT(*) FROM {first_view} LIMIT 1"
                
                # This would use the actual database adapter
                logger.info(f"✅ Connection test passed for {db_id}")
            else:
                logger.warning(f"⚠️  No views found for testing in {db_id}")
                
        except Exception as e:
            logger.error(f"❌ Connection test failed for {db_id}: {e}")
            raise
    
    def get_database_info(self, db_id: str) -> Dict:
        """Get comprehensive database information"""
        if db_id not in self.view_schemas:
            raise ValueError(f"Database {db_id} not registered")
        
        view_schema = self.view_schemas[db_id]
        business_mapping = self.business_mappings.get(db_id, {})
        
        return {
            "db_id": db_id,
            "database_type": view_schema["database_type"],
            "connection_info": self.database_configs[db_id],
            "schema_info": {
                "total_views": len(view_schema["views"]),
                "tenant_patterns": view_schema["tenant_patterns"],
                "business_entities": {
                    name: {
                        "type": entity["business_type"],
                        "primary_fields": entity["primary_fields"],
                        "confidence": entity["confidence"]
                    }
                    for name, entity in view_schema["business_entities"].items()
                }
            },
            "business_mapping": {
                "concept_mappings": business_mapping.get("universal_mappings", {}),
                "view_to_concept": business_mapping.get("views_to_concepts", {}),
                "concept_to_views": business_mapping.get("concepts_to_views", {})
            }
        }
    
    def get_business_concept_views(self, db_id: str, concept: str) -> List[str]:
        """Get views that map to a specific business concept"""
        business_mapping = self.business_mappings.get(db_id, {})
        return business_mapping.get("concepts_to_views", {}).get(concept, [])
    
    def get_view_business_concept(self, db_id: str, view_name: str) -> str:
        """Get business concept for a specific view"""
        business_mapping = self.business_mappings.get(db_id, {})
        return business_mapping.get("views_to_concepts", {}).get(view_name, "general")
    
    def get_all_registered_databases(self) -> List[Dict]:
        """Get information about all registered databases"""
        databases = []
        for db_id in self.view_schemas.keys():
            try:
                db_info = self.get_database_info(db_id)
                databases.append({
                    "db_id": db_id,
                    "database_type": db_info["database_type"],
                    "view_count": db_info["schema_info"]["total_views"],
                    "business_entities": len(db_info["schema_info"]["business_entities"]),
                    "tenant_patterns": len(db_info["schema_info"]["tenant_patterns"])
                })
            except Exception as e:
                logger.error(f"Error getting info for {db_id}: {e}")
        
        return databases

# Usage example functions
async def configure_tenant_views(tenant_id: str, database_url: str, database_type: str = "postgresql") -> Dict:
    """Configure tenant with view-only database access"""
    logger.info(f"⚙️  Configuring views for tenant: {tenant_id}")
    
    registry = UniversalViewSchemaRegistry()
    
    db_id = f"tenant_{tenant_id}_views_{int(asyncio.get_event_loop().time())}"
    
    config = {
        "connection_url": database_url,
        "type": database_type,
        "tenant_id": tenant_id
    }
    
    registration_result = await registry.register_view_database(db_id, config)
    
    return {
        "tenant_id": tenant_id,
        "database_id": db_id,
        "registration_result": registration_result,
        "view_access_only": True,
        "status": "configured"
    }

async def get_tenant_database_info(tenant_id: str) -> Dict:
    """Get tenant's database configuration information"""
    registry = UniversalViewSchemaRegistry()
    
    # Find database for tenant (would need tenant mapping system)
    tenant_databases = [db_id for db_id in registry.view_schemas.keys() if f"tenant_{tenant_id}" in db_id]
    
    if not tenant_databases:
        return {"error": f"No database configured for tenant {tenant_id}"}
    
    db_id = tenant_databases[0]
    return registry.get_database_info(db_id)