"""
Studio Services
===============

Services for agent and template functionality including blueprint validation,
builder orchestration, and MCP storage.

Service Classes:
- BlueprintValidatorService: Validate agent blueprints and configurations
- BuilderOrchestratorService: Route user instructions to appropriate builders
- MCPGraphBuilderService: Build semantic schema graphs for AI context
- MCPStorageService: Store schema graphs, agent memories, and embeddings
- MCPMemoryService: Manage agent execution memories for cross-session learning

Architecture:
- All services follow the class-based Service pattern
- Services are instantiated as singletons
- Integration with Model Context Protocol (MCP) standards
- Designed for agent development and template management

Usage:
    from services.studio import BlueprintValidatorService, MCPStorageService
    
    # Services are automatically available as instances
    is_valid = await blueprint_validator_service.validate(blueprint_data)
    await mcp_storage_service.store_schema_graph(workspace_id, schema_data)
"""

# Import main studio service classes
from backend.services.studio.blueprint_validator import BlueprintValidatorService, blueprint_validator_service
from backend.services.studio.builder_orchestrator import BuilderOrchestratorService, builder_orchestrator_service
from backend.services.studio.mcp_graph_builder import MCPGraphBuilderService, mcp_graph_builder_service
from backend.services.studio.mcp_storage import MCPStorageService, mcp_storage_service
from backend.services.studio.mcp_memory import MCPMemoryService, mcp_memory_service

# Export all studio services
__all__ = [
    # === Studio Services ===
    'BlueprintValidatorService',
    'BuilderOrchestratorService',
    'MCPGraphBuilderService',
    'MCPStorageService',
    'MCPMemoryService',
    
    # === Service Instances ===
    'blueprint_validator_service',
    'builder_orchestrator_service',
    'mcp_graph_builder_service',
    'mcp_storage_service',
    'mcp_memory_service'
]