"""
Agents Package

This package contains AI agent implementations that provide intelligent
automation and decision-making capabilities across different business domains.
Agents are autonomous components that can execute complex tasks with minimal
human intervention.

Agent Types:
- base.py: Abstract base classes and common agent interfaces
- analysis_agent.py: Data analysis and business intelligence agent
- domain_expert_agent.py: Specialized domain knowledge expert agent
- report_agent.py: Automated report generation and visualization agent
- visualization_planner.py: Data visualization strategy and planning agent
- workflow_agent.py: Business process automation and workflow management agent
- chat_agent.py: Conversational AI and natural language processing agent

System Architecture:
- Agents follow the autonomous agent pattern with perception, reasoning, and action
- Base classes provide common lifecycle management and state handling
- Domain-specific agents implement specialized business logic and expertise
- Integration with LLM providers, databases, and external APIs
- Support for both synchronous and asynchronous execution modes
- Built-in monitoring and performance tracking capabilities

Usage Examples:
    from backend.agents import AnalysisAgent, ReportAgent
    
    # Initialize agents
    analysis_agent = AnalysisAgent()
    report_agent = ReportAgent()
    
    # Execute analysis tasks
    context = {"data_source": "sales_db", "metrics": ["revenue", "growth"]}
    analysis_result = await analysis_agent.execute(context)
    
    # Generate reports
    report_context = {"data": analysis_result, "format": "pdf"}
    report = await report_agent.generate_report(report_context)
    
    # Agent coordination
    workflow_agent = WorkflowAgent(agents=[analysis_agent, report_agent])
    final_result = await workflow_agent.execute_workflow(workflow_config)

The agent system enables:
- Intelligent automation of complex business processes
- Scalable decision-making with consistent quality
- Reduced human intervention in routine tasks
- Integration of multiple data sources and systems
- Adaptive behavior based on context and feedback
"""

# Import agent classes for easy access
from backend.agents.base import AgentEngine, AgentEngineRegistry, AgentContext, AgentWorkflow, AgentExecutionResult, agent_registry
from backend.agents.analysis_agent import AnalysisAgentEngine
from backend.agents.domain_expert_agent import DomainExpertEngine
from backend.agents.report_agent import ReportAgentEngine
from backend.agents.visualization_planner import VisualizationPlannerAgent, get_visualization_planner


# Register agent engines
agent_registry.register("analysis", AnalysisAgentEngine)
agent_registry.register("domain", DomainExpertEngine)
agent_registry.register("report", ReportAgentEngine)
agent_registry.register("visualization", VisualizationPlannerAgent)


# Export all agent components
__all__ = [
    'AgentEngine',
    'AgentEngineRegistry',
    'AgentContext', 
    'AgentWorkflow',
    'AgentExecutionResult',
    'agent_registry',
    'AnalysisAgentEngine',
    'DomainExpertEngine',
    'ReportAgentEngine',
    'VisualizationPlannerAgent', 
    'get_visualization_planner'
]