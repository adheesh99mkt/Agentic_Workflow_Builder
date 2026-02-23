"""
Agent Engine Base Class and Plugin Registry
Defines the interface for all agent engines
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from pydantic import BaseModel
import logging

logger = logging.getLogger(__name__)


class AgentContext(BaseModel):
    """Context passed to agent engines"""
    workspace_id: str
    user_id: str
    user_input: str
    schema_metadata: Dict[str, Any]
    db_config: Dict[str, Any]
    session_context: Optional[Dict[str, Any]] = None


class AgentWorkflow(BaseModel):
    """Agent workflow definition (stored in database)"""
    intent: Dict[str, Any]
    sql_query: str
    validation_steps: list[Dict[str, Any]]
    explanation: str
    preview_data: Optional[Dict[str, Any]] = None
    metadata: Optional[Dict[str, Any]] = None


class AgentExecutionResult(BaseModel):
    """Result of agent execution"""
    success: bool
    workflow: Optional[AgentWorkflow] = None
    data: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    execution_log: Dict[str, Any]


class AgentEngine(ABC):
    """
    Abstract base class for agent engines
    
    All agent engines must implement:
    1. create_agent() - Interactive workflow creation
    2. execute_agent() - Execute stored workflow
    
    This allows engines to be added/removed as plugins
    """
    
    def __init__(self, engine_type: str, version: str = "1.0"):
        self.engine_type = engine_type
        self.version = version
    
    @abstractmethod
    async def create_agent(self, context: AgentContext) -> AgentWorkflow:
        """
        Create agent workflow through interactive process
        
        Steps (for Report Agent):
        1. Extract intent from user input
        2. Clarification loop (max 2-3 rounds)
        3. Schema matching
        4. SQL generation
        5. 3-step validation loop
        6. Natural language explanation
        7. Preview execution (LIMIT 5)
        8. Return workflow for human confirmation
        
        Args:
            context: AgentContext with user input and schema
            
        Returns:
            AgentWorkflow ready to be stored
        """
        pass
    
    @abstractmethod
    async def execute_agent(
        self,
        workflow: AgentWorkflow,
        context: AgentContext
    ) -> AgentExecutionResult:
        """
        Execute stored agent workflow
        
        Args:
            workflow: Stored workflow definition
            context: Execution context
            
        Returns:
            AgentExecutionResult with data and logs
        """
        pass
    
    def get_info(self) -> Dict[str, str]:
        """Get engine information"""
        return {
            "type": self.engine_type,
            "version": self.version,
            "class": self.__class__.__name__
        }


class AgentEngineRegistry:
    """
    Registry for agent engines
    Allows dynamic loading and removal of engines
    """
    
    def __init__(self):
        self._engines: Dict[str, type[AgentEngine]] = {}
    
    def register(self, engine_type: str, engine_class: type[AgentEngine]):
        """Register an agent engine"""
        self._engines[engine_type] = engine_class
        logger.info(f"Registered agent engine: {engine_type}")
    
    def unregister(self, engine_type: str):
        """Unregister an agent engine"""
        if engine_type in self._engines:
            del self._engines[engine_type]
            logger.info(f"Unregistered agent engine: {engine_type}")
    
    def get_engine(self, engine_type: str) -> Optional[type[AgentEngine]]:
        """Get engine class by type"""
        return self._engines.get(engine_type)
    
    def list_engines(self) -> list[str]:
        """List all registered engine types"""
        return list(self._engines.keys())
    
    def create_instance(self, engine_type: str) -> Optional[AgentEngine]:
        """Create engine instance"""
        engine_class = self.get_engine(engine_type)
        if engine_class:
            return engine_class()
        return None


# Global registry instance
agent_registry = AgentEngineRegistry()
