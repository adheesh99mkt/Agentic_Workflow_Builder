#!/usr/bin/env python3
"""
Test script to verify all refactored services work correctly
"""

import sys
import os

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__)))

def test_service_imports():
    """Test that all service classes can be imported"""
    print("Testing service imports...")
    
    try:
        # Test administration services
        from services.administration.email_service import EmailService
        from services.administration.permission_service import PermissionService
        from services.administration.usage_tracker import UsageTrackerService
        from services.administration.cost_calculator import CostCalculatorService
        from services.administration.encryption import EncryptionService
        from services.administration.menu_access_control import MenuAccessControlService
        from services.administration.custom_role_service import CustomRoleService
        
        print("✓ Administration services imported successfully")
        
        # Test developer services
        from services.developer.encryption import EncryptionService as DeveloperEncryptionService
        from services.developer.introspection import IntrospectionService
        from services.developer.openai_client import OpenAIClientService
        from services.developer.query_embeddings import QueryEmbeddingsService
        from services.developer.schema_intelligence import SchemaIntelligenceService
        from services.developer.schema_validator import SchemaValidatorService
        from services.developer.webhook_dispatcher import WebhookDispatcherService
        
        print("✓ Developer services imported successfully")
        
        # Test shared services
        from services.shared.cache_manager import CacheManagerService
        from services.shared.job_queue import JobQueueService
        from services.shared.policy_engine import PolicyEngineService
        from services.shared.result_cache import ResultCacheService
        from services.shared.semantic_cache import SemanticCacheService
        
        print("✓ Shared services imported successfully")
        
        # Test studio services
        from services.studio.blueprint_validator import BlueprintValidatorService
        from services.studio.builder_orchestrator import BuilderOrchestratorService
        from services.studio.mcp_graph_builder import MCPGraphBuilderService
        from services.studio.mcp_storage import MCPStorageService
        from services.studio.mcp_memory import MCPMemoryService
        
        print("✓ Studio services imported successfully")
        
        # Test profile services
        from backend.services.profile.keycloak_client import KeycloakClientService, keycloak_client_service
        
        print("✓ Profile services imported successfully")
        
        return True
        
    except Exception as e:
        print(f"✗ Import error: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_service_instances():
    """Test that service instances can be created"""
    print("\nTesting service instances...")
    
    try:
        # Test administration service instances
        from services.administration.email_service import email_service
        from services.administration.permission_service import permission_service
        from services.administration.usage_tracker import usage_tracker_service
        from services.administration.cost_calculator import cost_calculator_service
        from services.administration.encryption import encryption_service
        from services.administration.menu_access_control import menu_access_control_service
        from services.administration.custom_role_service import custom_role_service
        
        print("✓ Administration service instances created successfully")
        
        # Test developer service instances
        from services.developer.encryption import encryption_service as dev_encryption_service
        from services.developer.introspection import introspection_service
        from services.developer.openai_client import openai_client_service
        from services.developer.query_embeddings import query_embeddings_service
        from services.developer.schema_intelligence import schema_intelligence_service
        from services.developer.schema_validator import schema_validator_service
        from services.developer.webhook_dispatcher import webhook_dispatcher_service
        
        print("✓ Developer service instances created successfully")
        
        # Test shared service instances
        from services.shared.cache_manager import cache_manager_service
        from services.shared.job_queue import job_queue_service
        from services.shared.policy_engine import policy_engine_service
        from services.shared.result_cache import result_cache_service
        from services.shared.semantic_cache import semantic_cache_service
        
        print("✓ Shared service instances created successfully")
        
        # Test studio service instances
        from services.studio.blueprint_validator import blueprint_validator_service
        from services.studio.builder_orchestrator import builder_orchestrator_service
        from services.studio.mcp_graph_builder import mcp_graph_builder_service
        from services.studio.mcp_storage import mcp_storage_service
        from services.studio.mcp_memory import mcp_memory_service
        
        print("✓ Studio service instances created successfully")
        
        # Test profile service instances
        from backend.services.profile.keycloak_client import keycloak_client_service
        
        print("✓ Profile service instances created successfully")
        
        return True
        
    except Exception as e:
        print(f"✗ Instance creation error: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_main_import():
    """Test importing from main services package"""
    print("\nTesting main services package import...")
    
    try:
        from services import (
            EmailService,
            PermissionService,
            UsageTrackerService,
            CostCalculatorService,
            EncryptionService,
            MenuAccessControlService,
            CustomRoleService,
            DeveloperEncryptionService,
            IntrospectionService,
            OpenAIClientService,
            QueryEmbeddingsService,
            SchemaIntelligenceService,
            SchemaValidatorService,
            WebhookDispatcherService,
            CacheManagerService,
            JobQueueService,
            PolicyEngineService,
            ResultCacheService,
            SemanticCacheService,
            BlueprintValidatorService,
            BuilderOrchestratorService,
            MCPGraphBuilderService,
            MCPStorageService,
            MCPMemoryService,
            keycloak_client,
            KeycloakManagerService
        )
        
        print("✓ All services imported from main package successfully")
        return True
        
    except Exception as e:
        print(f"✗ Main package import error: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Run all tests"""
    print("=== Service Refactoring Test Suite ===\n")
    
    tests = [
        ("Service Imports", test_service_imports),
        ("Service Instances", test_service_instances),
        ("Main Package Import", test_main_import)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"--- {test_name} ---")
        if test_func():
            passed += 1
        print()
    
    print(f"=== Test Results ===")
    print(f"Passed: {passed}/{total}")
    
    if passed == total:
        print("🎉 All tests passed! Service refactoring is complete.")
        return 0
    else:
        print("❌ Some tests failed. Please check the errors above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())