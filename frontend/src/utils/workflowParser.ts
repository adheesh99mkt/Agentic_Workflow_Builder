import { Node, Edge, Position } from 'reactflow';
import { AgentWorkflowData } from '../types/schema';

export const parseAgentWorkflow = (agentData: AgentWorkflowData) => {
  const nodes: Node[] = [];
  const edges: Edge[] = [];

  // Create main agent node
  const mainAgentNode: Node = {
    id: agentData.agentId,
    type: 'agent',
    data: {
      label: agentData.agentType.charAt(0).toUpperCase() + agentData.agentType.slice(1),
      type: agentData.agentType,
      status: 'pending', // Default status, would come from actual data
      description: `Main ${agentData.agentType} agent`
    },
    position: { x: 0, y: 0 },
    sourcePosition: Position.Bottom,
    targetPosition: Position.Top,
    style: {
      width: 220
    }
  };

  nodes.push(mainAgentNode);

  // Create sub-agent nodes and connect them
  if (agentData.subAgents?.visualization) {
    const visualizationNode: Node = {
      id: agentData.subAgents.visualization.id,
      type: 'visualization',
      data: {
        label: 'Visualization',
        status: agentData.subAgents.visualization.status,
        description: 'Visualization planning agent'
      },
      position: { x: -300, y: 150 },
      sourcePosition: Position.Bottom,
      targetPosition: Position.Top,
      style: {
        width: 220
      }
    };
    
    nodes.push(visualizationNode);
    
    // Connect main agent to visualization
    edges.push({
      id: `e-${agentData.agentId}-${agentData.subAgents.visualization.id}`,
      source: agentData.agentId,
      target: agentData.subAgents.visualization.id,
      animated: true,
      style: { stroke: '#8b5cf6' },
      type: 'smoothstep'
    });
  }

  if (agentData.subAgents?.summary) {
    const summaryNode: Node = {
      id: agentData.subAgents.summary.id,
      type: 'summary',
      data: {
        label: 'Summary',
        status: agentData.subAgents.summary.status,
        description: 'Summary generation agent'
      },
      position: { x: -100, y: 150 },
      sourcePosition: Position.Bottom,
      targetPosition: Position.Top,
      style: {
        width: 220
      }
    };
    
    nodes.push(summaryNode);
    
    // Connect main agent to summary
    edges.push({
      id: `e-${agentData.agentId}-${agentData.subAgents.summary.id}`,
      source: agentData.agentId,
      target: agentData.subAgents.summary.id,
      animated: true,
      style: { stroke: '#3b82f6' },
      type: 'smoothstep'
    });
  }

  if (agentData.subAgents?.insights) {
    const insightsNode: Node = {
      id: agentData.subAgents.insights.id,
      type: 'insights',
      data: {
        label: 'Insights',
        status: agentData.subAgents.insights.status,
        description: 'Insights analysis agent'
      },
      position: { x: 100, y: 150 },
      sourcePosition: Position.Bottom,
      targetPosition: Position.Top,
      style: {
        width: 220
      }
    };
    
    nodes.push(insightsNode);
    
    // Connect main agent to insights
    edges.push({
      id: `e-${agentData.agentId}-${agentData.subAgents.insights.id}`,
      source: agentData.agentId,
      target: agentData.subAgents.insights.id,
      animated: true,
      style: { stroke: '#eab308' },
      type: 'smoothstep'
    });
  }

  if (agentData.subAgents?.professional) {
    const professionalNode: Node = {
      id: agentData.subAgents.professional.id,
      type: 'professional',
      data: {
        label: 'Professional',
        status: agentData.subAgents.professional.status,
        description: 'Professional analysis agent'
      },
      position: { x: 300, y: 150 },
      sourcePosition: Position.Bottom,
      targetPosition: Position.Top,
      style: {
        width: 220
      }
    };
    
    nodes.push(professionalNode);
    
    // Connect main agent to professional
    edges.push({
      id: `e-${agentData.agentId}-${agentData.subAgents.professional.id}`,
      source: agentData.agentId,
      target: agentData.subAgents.professional.id,
      animated: true,
      style: { stroke: '#ef4444' },
      type: 'smoothstep'
    });
  }

  // Add any custom connections if defined
  if (agentData.connections) {
    agentData.connections.forEach(conn => {
      edges.push({
        id: `e-${conn.source}-${conn.target}`,
        source: conn.source,
        target: conn.target,
        animated: true,
        style: { stroke: '#4dabf7' },
        type: 'smoothstep'
      });
    });
  }

  return { nodes, edges };
};