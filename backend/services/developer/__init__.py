"""
Developer Services
=================

Services for developer functionality including schema intelligence,
query embeddings, and development tools.

Service Classes:
- EncryptionService: Handle database credential encryption using Fernet
- IntrospectionService: Database schema introspection for PostgreSQL
- OpenAIClientService: OpenAI API client wrapper with caching support
- QueryEmbeddingsService: Generate and manage query embeddings for semantic search
- SchemaIntelligenceService: Convert raw database schemas into semantic intelligence
- SchemaValidatorService: Validate schema definitions and constraints
- WebhookDispatcherService: Handle webhook notifications and callbacks

Architecture:
- All services follow the class-based Service pattern
- Services are instantiated as singletons
- Designed for AI/ML development workflows
- Integration with MCP (Model Context Protocol) storage

Usage:
    from services.developer import SchemaIntelligenceService, OpenAIClientService
    
    # Services are automatically available as instances
    schema_result = await schema_intelligence_service.process_schema(raw_schema)
    client = openai_client_service.client
"""

# Import main developer service classes
from backend.services.developer.encryption import EncryptionService
from backend.services.developer.introspection import IntrospectionService
from backend.services.developer.openai_client import OpenAIClientService, get_openai_client
from backend.services.developer.query_embeddings import QueryEmbeddingsService
from backend.services.developer.schema_intelligence import SchemaIntelligenceService
from backend.services.developer.schema_validator import SchemaValidatorService
from backend.services.developer.webhook_dispatcher import WebhookDispatcherService

__all__ = [
    # === Developer Services ===
    'EncryptionService',
    'IntrospectionService',
    'OpenAIClientService',
    'get_openai_client',
    'QueryEmbeddingsService',
    'SchemaIntelligenceService',
    'SchemaValidatorService',
    'WebhookDispatcherService'
]