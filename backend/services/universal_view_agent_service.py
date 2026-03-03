from typing import Dict, List, Optional
from uuid import UUID, uuid4
import asyncio
import logging
from datetime import datetime
from .universal_view_schema_registry import UniversalViewSchemaRegistry
from .view_based_query_engine import ViewBasedQueryEngine
from ..adapters.universal_view_adapters import UniversalViewAdapterFactory

logger = logging.getLogger(__name__)

class UniversalViewAgentService:
    def __init__(self):
        self.schema_registry = UniversalViewSchemaRegistry()
        self.query_engine = ViewBasedQueryEngine(self.schema_registry.schema_discovery)
        self.view_adapter_factory = UniversalViewAdapterFactory
        self.agents = {}  # {agent_id: agent_config}
        self.tenant_databases = {}  # {tenant_id: db_id}
        self.agent_sessions = {}  # {session_id: {agent_id, tenant_id, created_at}}
        
    async def create_view_based_agent(self, tenant_id: str, agent_config: Dict) -> Dict:
        """
        Create agent that works with tenant's view-based database
        STRICT VIEW-ONLY ACCESS POLICY
        """
        logger.info(f"🤖 Creating view-based agent for tenant: {tenant_id}")
        
        # 1. Get tenant's database
        db_id = self.tenant_databases.get(tenant_id)
        if not db_id:
            raise ValueError(f"No database configured for tenant {tenant_id}")
        
        # 2. Validate database connection
        db_context = self.schema_registry.view_schemas.get(db_id)
        if not db_context:
            raise ValueError(f"Database context not found for {db_id}")
        
        adapter = self.view_adapter_factory.create_adapter(
            db_context["database_type"], 
            self.schema_registry.database_configs[db_id]
        )
        
        # 3. Test connection
        is_connected = await adapter.test_connection()
        if not is_connected:
            raise ValueError("Cannot connect to tenant database")
        
        # 4. Create agent configuration
        agent_id = str(uuid4())
        session_id = str(uuid4())
        
        agent_config_result = {
            "agent_id": agent_id,
            "session_id": session_id,
            "tenant_id": tenant_id,
            "database_id": db_id,
            "name": agent_config.get("name", f"Agent_{agent_id[:8]}"),
            "description": agent_config.get("description", ""),
            "capabilities": ["view_query_execution", "business_analysis", "natural_language_processing"],
            "business_domain": agent_config.get("business_domain", "general"),
            "view_access_only": True,  # Strict view-only access
            "database_type": db_context["database_type"],
            "view_count": len(db_context["views"]),
            "tenant_patterns": len(db_context["tenant_patterns"]),
            "created_at": datetime.now().isoformat(),
            "status": "active"
        }
        
        # 5. Store agent and session
        self.agents[agent_id] = agent_config_result
        self.agent_sessions[session_id] = {
            "agent_id": agent_id,
            "tenant_id": tenant_id,
            "created_at": datetime.now().isoformat(),
            "last_activity": datetime.now().isoformat()
        }
        
        self.tenant_databases[tenant_id] = db_id
        
        logger.info(f"✅ Agent created successfully: {agent_id}")
        return agent_config_result
    
    async def execute_agent_query(self, agent_id: str, query: str, session_id: str = None) -> Dict:
        """
        Execute query through universal view-based agent
        TEMPORARILY NO TENANT FILTERING
        """
        # 1. Get agent configuration
        agent_config = self.agents.get(agent_id)
        if not agent_config:
            raise ValueError(f"Agent {agent_id} not found")
        
        # Validate session
        if session_id:
            session_info = self.agent_sessions.get(session_id)
            if not session_info or session_info["agent_id"] != agent_id:
                raise ValueError(f"Invalid session {session_id} for agent {agent_id}")
            # Update last activity
            self.agent_sessions[session_id]["last_activity"] = datetime.now().isoformat()
        
        # TEMPORARILY REMOVED - No tenant ID required for now
        # tenant_id = agent_config["tenant_id"]
        tenant_id = "workspace_level"  # Placeholder
        db_id = agent_config["database_id"]
        
        logger.info(f"🔍 Executing query for agent {agent_id}: {query}")
        
        # 2. Process through view-based query engine
        try:
            query_result = await self.query_engine.process_view_based_query(
                query, db_id, tenant_id  # tenant_id is placeholder
            )
        except Exception as e:
            logger.error(f"Query processing failed: {e}")
            raise ValueError(f"Failed to process query: {str(e)}")
        
        # 3. Execute query through view adapter
        if query_result["is_safe"]:
            db_context = self.schema_registry.view_schemas[db_id]
            adapter = self.view_adapter_factory.create_adapter(
                db_context["database_type"], 
                self.schema_registry.database_configs[db_id]
            )
            
            try:
                results = await adapter.execute_view_query(query_result["generated_sql"])
                
                execution_result = {
                    "agent_id": agent_id,
                    "session_id": session_id,
                    "query": query,
                    "sql_executed": query_result["generated_sql"],
                    "results": results,
                    "row_count": len(results),
                    "execution_time": datetime.now().isoformat(),
                    "view_access_only": True,
                    # "tenant_id": tenant_id,  # REMOVED for now
                    "workspace_level": True,  # New indicator
                    "database_id": db_id
                }
                
                logger.info(f"✅ Query executed successfully: {len(results)} rows returned")
                return execution_result
                
            except Exception as e:
                logger.error(f"Query execution failed: {e}")
                raise ValueError(f"Failed to execute query: {str(e)}")
        else:
            raise ValueError("Generated query failed safety validation")
    
    async def configure_tenant_database(self, tenant_id: str, database_config: Dict) -> Dict:
        """
        Configure view-based database for tenant
        """
        logger.info(f"⚙️  Configuring database for tenant: {tenant_id}")
        
        # 1. Validate database connection
        try:
            adapter = self.view_adapter_factory.create_adapter(
                database_config["type"], 
                database_config["connection"]
            )
            
            is_valid = await adapter.test_connection()
            if not is_valid:
                raise ValueError("Invalid database connection")
                
        except Exception as e:
            logger.error(f"Database connection test failed: {e}")
            raise ValueError(f"Database connection failed: {str(e)}")
        
        # 2. Register database in schema registry
        db_id = f"tenant_{tenant_id}_views_{int(datetime.now().timestamp())}"
        
        try:
            registration_result = await self.schema_registry.register_view_database(
                db_id,
                {
                    "connection_url": database_config["connection_url"],
                    "type": database_config["type"],
                    "tenant_id": tenant_id
                }
            )
        except Exception as e:
            logger.error(f"Database registration failed: {e}")
            raise ValueError(f"Database registration failed: {str(e)}")
        
        # 3. Store tenant-database mapping
        self.tenant_databases[tenant_id] = db_id
        
        configuration_result = {
            "tenant_id": tenant_id,
            "database_id": db_id,
            "database_type": database_config["type"],
            "view_count": registration_result["view_count"],
            "business_entities": registration_result["business_entities"],
            "tenant_patterns": len(registration_result["tenant_patterns"]),
            "status": "configured",
            "configured_at": datetime.now().isoformat()
        }
        
        logger.info(f"✅ Database configured successfully for tenant {tenant_id}")
        return configuration_result
    
    async def get_tenant_agent_info(self, tenant_id: str) -> Dict:
        """Get information about tenant's agent configuration"""
        db_id = self.tenant_databases.get(tenant_id)
        if not db_id:
            return {"error": f"No database configured for tenant {tenant_id}"}
        
        # Get database info
        db_info = self.schema_registry.get_database_info(db_id)
        
        # Get active agents for tenant
        tenant_agents = [
            agent for agent in self.agents.values() 
            if agent["tenant_id"] == tenant_id
        ]
        
        return {
            "tenant_id": tenant_id,
            "database_configured": True,
            "database_id": db_id,
            "database_type": db_info["database_type"],
            "view_count": db_info["schema_info"]["total_views"],
            "business_entities": len(db_info["schema_info"]["business_entities"]),
            "tenant_patterns": len(db_info["schema_info"]["tenant_patterns"]),
            "active_agents": len(tenant_agents),
            "agents": [
                {
                    "agent_id": agent["agent_id"],
                    "name": agent["name"],
                    "created_at": agent["created_at"],
                    "status": agent["status"]
                }
                for agent in tenant_agents
            ]
        }
    
    async def list_tenant_agents(self, tenant_id: str) -> List[Dict]:
        """List all agents for a tenant"""
        return [
            {
                "agent_id": agent["agent_id"],
                "name": agent["name"],
                "description": agent["description"],
                "created_at": agent["created_at"],
                "status": agent["status"],
                "capabilities": agent["capabilities"]
            }
            for agent in self.agents.values()
            if agent["tenant_id"] == tenant_id
        ]
    
    async def get_agent_session_info(self, session_id: str) -> Dict:
        """Get information about an agent session"""
        session_info = self.agent_sessions.get(session_id)
        if not session_info:
            raise ValueError(f"Session {session_id} not found")
        
        agent_info = self.agents.get(session_info["agent_id"])
        if not agent_info:
            raise ValueError(f"Agent for session {session_id} not found")
        
        return {
            "session_id": session_id,
            "agent_id": session_info["agent_id"],
            "tenant_id": session_info["tenant_id"],
            "agent_name": agent_info["name"],
            "created_at": session_info["created_at"],
            "last_activity": session_info["last_activity"],
            "status": agent_info["status"]
        }
    
    async def cleanup_inactive_sessions(self, max_age_hours: int = 24):
        """Clean up inactive agent sessions"""
        current_time = datetime.now()
        inactive_sessions = []
        
        for session_id, session_info in self.agent_sessions.items():
            last_activity = datetime.fromisoformat(session_info["last_activity"])
            age_hours = (current_time - last_activity).total_seconds() / 3600
            
            if age_hours > max_age_hours:
                inactive_sessions.append(session_id)
        
        # Remove inactive sessions
        for session_id in inactive_sessions:
            del self.agent_sessions[session_id]
        
        logger.info(f"🧹 Cleaned up {len(inactive_sessions)} inactive sessions")
        return len(inactive_sessions)

# Global service instance
_universal_agent_service = None

def get_universal_agent_service() -> UniversalViewAgentService:
    """Get singleton instance of UniversalViewAgentService"""
    global _universal_agent_service
    if _universal_agent_service is None:
        _universal_agent_service = UniversalViewAgentService()
    return _universal_agent_service

# Convenience functions
async def create_agent_for_tenant(tenant_id: str, agent_config: Dict) -> Dict:
    """Create agent for tenant"""
    service = get_universal_agent_service()
    return await service.create_view_based_agent(tenant_id, agent_config)

async def execute_query_for_agent(agent_id: str, query: str, session_id: str = None) -> Dict:
    """Execute query through agent"""
    service = get_universal_agent_service()
    return await service.execute_agent_query(agent_id, query, session_id)

async def configure_database_for_tenant(tenant_id: str, database_config: Dict) -> Dict:
    """Configure database for tenant"""
    service = get_universal_agent_service()
    return await service.configure_tenant_database(tenant_id, database_config)