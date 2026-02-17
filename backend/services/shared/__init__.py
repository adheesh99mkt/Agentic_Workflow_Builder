"""
Shared Services
===============

Common utility services used across the application.
These services provide shared functionality that multiple modules depend on.

Service Classes:
- CacheManagerService: Generic caching functionality with Redis and in-memory fallback
- JobQueueService: Background job processing with async task management
- PolicyEngineService: Business rule and policy enforcement engine
- ResultCacheService: Cache for computation results and query responses
- SemanticCacheService: Semantic-aware caching system for AI workflows

Architecture:
- All services follow the class-based Service pattern
- Services are instantiated as singletons
- Designed for cross-domain utility functions
- Support for both synchronous and asynchronous operations

Usage:
    from services.shared import CacheManagerService, JobQueueService
    
    # Services are automatically available as instances
    await cache_manager_service.set("key", "value", ttl=3600)
    await job_queue_service.enqueue_task("task_name", payload)
"""

# Import main shared service classes
from backend.services.shared.cache_manager import CacheManagerService
from backend.services.shared.job_queue import JobQueueService
from backend.services.shared.policy_engine import PolicyEngineService
from backend.services.shared.result_cache import ResultCacheService
from backend.services.shared.semantic_cache import SemanticCacheService

# Export all shared services
__all__ = [
    # === Shared Utility Services ===
    'CacheManagerService',
    'JobQueueService',
    'PolicyEngineService',
    'ResultCacheService',
    'SemanticCacheService'
]