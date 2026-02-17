"""
Blueprint Builder Base Classes and Registry

This module defines the plugin interface for blueprint builders.
Each builder (Report, Analysis, etc.) is a completely independent plugin
that can be added or removed without affecting other builders.

Key Principle: Complete Decoupling
- Builders are registered in a registry
- Each builder is self-contained
- Removing a builder doesn't break the system
- Adding a new builder doesn't require changes to existing code
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from backend.blueprints.models import Blueprint, BusinessContext
from pydantic import BaseModel
import logging

logger = logging.getLogger(__name__)


class BuilderContext(BaseModel):
    """
    Context passed to blueprint builders
    Similar to AgentContext but for blueprint creation
    """
    workspace_id: str
    user_id: str
    user_input: str
    schema_metadata: Dict[str, Any]
    session_context: Optional[Dict[str, Any]] = None


class BlueprintBuilder(ABC):
    """
    Abstract base class for blueprint builders
    
    All blueprint builders MUST implement this interface.
    This ensures complete decoupling - each builder is a plugin.
    
    Examples:
    - ReportBuilder (creates ReportBlueprints)
    - AnalysisBuilder (creates AnalysisBlueprints)
    - ForecastBuilder (creates ForecastBlueprints) - future
    - OptimizationBuilder (creates OptimizationBlueprints) - future
    """
    
    def __init__(self, builder_type: str, version: str = "1.0"):
        self.builder_type = builder_type
        self.version = version
    
    @abstractmethod
    async def create_blueprint(
        self,
        context: BuilderContext
    ) -> Blueprint:
        """
        Create a blueprint from user input
        
        This is the ONLY required method for a builder.
        Each builder decides HOW to create its blueprint.
        
        Args:
            context: Builder context with user input and schema
            
        Returns:
            Blueprint (schema-agnostic intelligence structure)
        """
        pass
    
    def get_info(self) -> Dict[str, str]:
        """
        Get builder information
        """
        return {
            "type": self.builder_type,
            "version": self.version,
            "class": self.__class__.__name__
        }
    
    def supports_domain(self, domain: str) -> bool:
        """
        Check if this builder supports a specific domain
        
        Optional: Builders can override to specify domain support
        """
        return True
    
    def get_supported_personas(self) -> list[str]:
        """
        Get list of personas this builder supports
        
        Optional: Builders can override to specify persona support
        """
        return []


class BlueprintBuilderRegistry:
    """
    Registry for blueprint builders
    
    Allows dynamic loading and removal of builders.
    This is the SAME pattern as AgentEngineRegistry.
    
    Key Features:
    - Register new builders at runtime
    - Unregister builders without affecting others
    - List available builders
    - Create builder instances
    """
    
    def __init__(self):
        self._builders: Dict[str, type[BlueprintBuilder]] = {}
        logger.info("Blueprint Builder Registry initialized")
    
    def register(
        self,
        builder_type: str,
        builder_class: type[BlueprintBuilder]
    ):
        """
        Register a blueprint builder
        
        Example:
            registry.register("report", ReportBuilder)
            registry.register("analysis", AnalysisBuilder)
        """
        if not issubclass(builder_class, BlueprintBuilder):
            raise ValueError(
                f"{builder_class} must inherit from BlueprintBuilder"
            )
        
        self._builders[builder_type] = builder_class
        logger.info(f"Registered blueprint builder: {builder_type}")
    
    def unregister(self, builder_type: str):
        """
        Unregister a blueprint builder
        
        This is SAFE - removing a builder doesn't affect others
        """
        if builder_type in self._builders:
            del self._builders[builder_type]
            logger.info(f"Unregistered blueprint builder: {builder_type}")
        else:
            logger.warning(f"Builder not found: {builder_type}")
    
    def get_builder(
        self,
        builder_type: str
    ) -> Optional[type[BlueprintBuilder]]:
        """
        Get builder class by type
        """
        return self._builders.get(builder_type)
    
    def list_builders(self) -> list[str]:
        """
        List all registered builder types
        """
        return list(self._builders.keys())
    
    def create_instance(
        self,
        builder_type: str
    ) -> Optional[BlueprintBuilder]:
        """
        Create builder instance
        
        Returns None if builder type not found
        """
        builder_class = self.get_builder(builder_type)
        if builder_class:
            return builder_class()
        
        logger.error(f"Builder type not found: {builder_type}")
        return None
    
    def is_registered(self, builder_type: str) -> bool:
        """
        Check if a builder type is registered
        """
        return builder_type in self._builders


# Global registry instance
blueprint_builder_registry = BlueprintBuilderRegistry()


def register_builder(builder_type: str, builder_class: type[BlueprintBuilder]):
    """
    Convenience function to register a builder
    """
    blueprint_builder_registry.register(builder_type, builder_class)


def get_builder(builder_type: str) -> Optional[BlueprintBuilder]:
    """
    Convenience function to get a builder instance
    """
    return blueprint_builder_registry.create_instance(builder_type)


def list_available_builders() -> list[str]:
    """
    Convenience function to list available builders
    """
    return blueprint_builder_registry.list_builders()
