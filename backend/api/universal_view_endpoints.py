from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from typing import Dict, List, Optional
from datetime import datetime
import logging
from .universal_view_agent_service import (
    get_universal_agent_service,
    create_agent_for_tenant,
    execute_query_for_agent,
    configure_database_for_tenant
)

logger = logging.getLogger(__name__)

# Create router
router = APIRouter(prefix="/api/universal-view-agents", tags=["universal-agents"])

# Pydantic models
class DatabaseConfigRequest(BaseModel):
    type: str  # postgresql, mysql, sqlite
    connection_url: str
    tenant_id: str
    business_domain: str = "general"

class AgentConfigRequest(BaseModel):
    name: str
    description: str = ""
    business_domain: str = "general"
    capabilities: List[str] = ["query_execution"]

class QueryExecutionRequest(BaseModel):
    query: str
    agent_id: str
    session_id: Optional[str] = None

class AgentResponse(BaseModel):
    agent_id: str
    session_id: str
    name: str
    description: str
    tenant_id: str
    database_id: str
    database_type: str
    view_count: int
    business_domain: str
    capabilities: List[str]
    view_access_only: bool
    created_at: str
    status: str

class QueryExecutionResponse(BaseModel):
    agent_id: str
    session_id: Optional[str]
    query: str
    sql_executed: str
    results: List[Dict]
    row_count: int
    execution_time: str
    view_access_only: bool
    tenant_id: str
    database_id: str

class DatabaseConfigResponse(BaseModel):
    tenant_id: str
    database_id: str
    database_type: str
    view_count: int
    business_entities: int
    tenant_patterns: int
    status: str
    configured_at: str

class TenantAgentInfoResponse(BaseModel):
    tenant_id: str
    database_configured: bool
    database_id: Optional[str]
    database_type: Optional[str]
    view_count: int
    business_entities: int
    tenant_patterns: int
    active_agents: int
    agents: List[Dict]

# API Endpoints

@router.post("/tenants/{tenant_id}/configure-database", response_model=DatabaseConfigResponse)
async def configure_tenant_database_endpoint(tenant_id: str, config: DatabaseConfigRequest):
    """
    Configure view-based database for tenant
    STRICT VIEW-ONLY ACCESS - NO TABLE ACCESS ALLOWED
    """
    logger.info(f"🔧 Configuring database for tenant: {tenant_id}")
    
    try:
        # Validate tenant_id matches request
        if config.tenant_id != tenant_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Tenant ID mismatch between URL and request body"
            )
        
        database_config = {
            "type": config.type,
            "connection_url": config.connection_url,
            "connection": {
                "host": "extracted_from_url",  # Would parse from connection_url in production
                "port": 5432 if config.type == "postgresql" else 3306,
                "user": "extracted_from_url",
                "password": "extracted_from_url",
                "database": "extracted_from_url"
            }
        }
        
        result = await configure_database_for_tenant(tenant_id, database_config)
        
        return DatabaseConfigResponse(**result)
        
    except ValueError as e:
        logger.error(f"Database configuration failed for tenant {tenant_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Unexpected error configuring database for tenant {tenant_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to configure database"
        )

@router.post("/agents", response_model=AgentResponse)
async def create_agent_endpoint(tenant_id: str, config: AgentConfigRequest):
    """
    Create universal view-based agent for tenant
    """
    logger.info(f"🤖 Creating agent for tenant: {tenant_id}")
    
    try:
        agent_config = {
            "name": config.name,
            "description": config.description,
            "business_domain": config.business_domain,
            "capabilities": config.capabilities
        }
        
        result = await create_agent_for_tenant(tenant_id, agent_config)
        
        return AgentResponse(**result)
        
    except ValueError as e:
        logger.error(f"Agent creation failed for tenant {tenant_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Unexpected error creating agent for tenant {tenant_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create agent"
        )

@router.post("/agents/{agent_id}/execute", response_model=QueryExecutionResponse)
async def execute_agent_query_endpoint(agent_id: str, request: QueryExecutionRequest):
    """
    Execute query through view-based agent
    STRICT VIEW-ONLY ACCESS - NO TABLE ACCESS ALLOWED
    TEMPORARILY NO TENANT FILTERING
    """
    logger.info(f"🔍 Executing query through agent: {agent_id}")
    
    try:
        # Validate agent_id matches request
        if request.agent_id != agent_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Agent ID mismatch between URL and request body"
            )
        
        # TEMPORARILY REMOVED - No tenant ID validation
        # The system will work at workspace level for now
        result = await execute_query_for_agent(
            agent_id, 
            request.query, 
            request.session_id
        )
        
        return QueryExecutionResponse(**result)
        
    except ValueError as e:
        logger.error(f"Query execution failed for agent {agent_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Unexpected error executing query for agent {agent_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to execute query"
        )

@router.get("/tenants/{tenant_id}/info", response_model=TenantAgentInfoResponse)
async def get_tenant_agent_info_endpoint(tenant_id: str):
    """
    Get tenant's agent and database configuration information
    """
    logger.info(f"ℹ️  Getting agent info for tenant: {tenant_id}")
    
    try:
        service = get_universal_agent_service()
        result = await service.get_tenant_agent_info(tenant_id)
        
        if "error" in result:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=result["error"]
            )
        
        return TenantAgentInfoResponse(**result)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting tenant info for {tenant_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve tenant information"
        )

@router.get("/tenants/{tenant_id}/agents")
async def list_tenant_agents_endpoint(tenant_id: str):
    """
    List all agents for a tenant
    """
    logger.info(f"📋 Listing agents for tenant: {tenant_id}")
    
    try:
        service = get_universal_agent_service()
        agents = await service.list_tenant_agents(tenant_id)
        
        return {
            "tenant_id": tenant_id,
            "agent_count": len(agents),
            "agents": agents
        }
        
    except Exception as e:
        logger.error(f"Error listing agents for tenant {tenant_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to list agents"
        )

@router.get("/sessions/{session_id}/info")
async def get_session_info_endpoint(session_id: str):
    """
    Get information about an agent session
    """
    logger.info(f"ℹ️  Getting session info: {session_id}")
    
    try:
        service = get_universal_agent_service()
        session_info = await service.get_agent_session_info(session_id)
        
        return {
            "session_id": session_info["session_id"],
            "agent_id": session_info["agent_id"],
            "agent_name": session_info["agent_name"],
            "tenant_id": session_info["tenant_id"],
            "created_at": session_info["created_at"],
            "last_activity": session_info["last_activity"],
            "status": session_info["status"]
        }
        
    except ValueError as e:
        logger.error(f"Session not found: {session_id}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Error getting session info for {session_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve session information"
        )

@router.get("/health")
async def health_check_endpoint():
    """
    Health check for universal agent service
    """
    try:
        service = get_universal_agent_service()
        # Simple health check
        return {
            "status": "healthy",
            "service": "universal-view-agent-service",
            "timestamp": datetime.now().isoformat(),
            "agent_count": len(service.agents),
            "database_count": len(service.tenant_databases),
            "session_count": len(service.agent_sessions)
        }
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return {
            "status": "unhealthy",
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }

@router.delete("/sessions/{session_id}")
async def cleanup_session_endpoint(session_id: str):
    """
    Clean up an agent session
    """
    logger.info(f"🧹 Cleaning up session: {session_id}")
    
    try:
        service = get_universal_agent_service()
        if session_id in service.agent_sessions:
            del service.agent_sessions[session_id]
            return {"message": f"Session {session_id} cleaned up successfully"}
        else:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Session {session_id} not found"
            )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error cleaning up session {session_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to clean up session"
        )

# Example usage endpoints
@router.post("/examples/configure-sample-tenant")
async def configure_sample_tenant():
    """
    Example endpoint to configure a sample tenant with PostgreSQL
    """
    tenant_id = "sample_tenant_123"
    
    sample_config = {
        "type": "postgresql",
        "connection_url": "postgresql://user:password@localhost:5432/sample_db",
        "connection": {
            "host": "localhost",
            "port": 5432,
            "user": "user",
            "password": "password",
            "database": "sample_db"
        }
    }
    
    try:
        result = await configure_database_for_tenant(tenant_id, sample_config)
        return {
            "message": "Sample tenant configured successfully",
            "tenant_id": tenant_id,
            "result": result
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to configure sample tenant: {str(e)}"
        )

@router.post("/examples/create-sample-agent")
async def create_sample_agent():
    """
    Example endpoint to create a sample agent
    """
    tenant_id = "sample_tenant_123"
    
    sample_agent_config = {
        "name": "Sample Business Analyst",
        "description": "Sample agent for business analysis",
        "business_domain": "general",
        "capabilities": ["query_execution", "business_analysis"]
    }
    
    try:
        result = await create_agent_for_tenant(tenant_id, sample_agent_config)
        return {
            "message": "Sample agent created successfully",
            "result": result
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create sample agent: {str(e)}"
        )