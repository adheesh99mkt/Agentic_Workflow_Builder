"""
Blueprints Package

This package provides a blueprint system for defining reusable agent templates
and patterns. Blueprints enable consistent agent creation, configuration management,
and template-based deployment across workspaces.

Core Components:
- base.py: Abstract base classes and interfaces for blueprint definitions
- mapper.py: Translation engine that converts blueprints to executable agents
- models.py: Data models and schemas for blueprint persistence and validation
- query_engine.py: SQL query generation from blueprint specifications
- validator.py: Blueprint validation and integrity checking

System Architecture:
- Blueprints define agent templates with configurable parameters
- Mapper translates abstract blueprints into concrete agent implementations
- Query engine generates database queries from blueprint specifications
- Models provide structured data representation for blueprint storage
- Validator ensures blueprint consistency and prevents invalid configurations

Usage Examples:
    from backend.blueprints import BlueprintMapper, BlueprintValidator
    
    # Create and validate a blueprint
    blueprint = create_blueprint_template()
    validator = BlueprintValidator()
    is_valid = await validator.validate(blueprint)
    
    # Convert blueprint to executable agent
    mapper = BlueprintMapper()
    agent = await mapper.blueprint_to_agent(blueprint)
    
    # Generate queries from blueprint
    query_engine = QueryEngine()
    sql_queries = query_engine.generate_queries(blueprint)

The blueprint system enables:
- Template-based agent creation with consistent patterns
- Reusable configurations across multiple workspaces
- Version-controlled agent definitions
- Automated validation of agent configurations
- Separation of agent design from implementation details
"""

# Import core blueprint components for easy access
from backend.blueprints.base import BlueprintBase
from backend.blueprints.mapper import BlueprintMapper
from backend.blueprints.models import BlueprintModel
from backend.blueprints.query_engine import QueryEngine
from backend.blueprints.validator import BlueprintValidator

# Export all blueprint components
__all__ = [
    'BlueprintBase',
    'BlueprintMapper',
    'BlueprintModel',
    'QueryEngine',
    'BlueprintValidator'
]