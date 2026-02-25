/* eslint-disable @typescript-eslint/no-explicit-any */
import { useMemo } from 'react';
import ReactFlow, {
    Controls,
    Background,
    MiniMap,
    useNodesState,
    useEdgesState,
    Node,
    Edge,
    Position
} from 'reactflow';
import 'reactflow/dist/style.css';

// Import custom node types
import AgentNode from './nodes/AgentNode';
import VisualizationNode from './nodes/VisualizationNode';
import SummaryNode from './nodes/SummaryNode';
import InsightsNode from './nodes/InsightsNode';
import ProfessionalNode from './nodes/ProfessionalNode';

// Import workflow parser utility
import { parseAgentWorkflow } from '../../utils/workflowParser';

interface WorkflowGraphProps {
    workflow: any;
    interactive?: boolean;
}

// Helper to sanitize nodes and generate auto-layout (simple vertical stack)
const parseWorkflow = (wf: any) => {
    let nodes: Node[] = [];
    const edges: Edge[] = [];

    if (!wf) return { nodes, edges };

    // Check if this is an agent workflow data structure
    if (wf.agentId && wf.agentType) {
        // This is an AgentWorkflowData structure, use the utility parser
        const { nodes: agentNodes, edges: agentEdges } = parseAgentWorkflow(wf);
        return { nodes: agentNodes, edges: agentEdges };
    }

    // Heuristic: Check if 'nodes' array exists, or if keys are steps
    // Strategy: Treat top-level keys as node IDs if wf is an object and not an array

    let steps: any[] = [];

    if (Array.isArray(wf)) {
        steps = wf.map((step, idx) => ({ id: step.id || `step-${idx}`, ...step }));
    } else if (wf.steps && Array.isArray(wf.steps)) {
        steps = wf.steps;
    } else if (typeof wf === 'object') {
        // Dict format: { "node1": { ... }, "node2": { ... } }
        steps = Object.entries(wf).map(([key, val]: [string, any]) => ({
            id: key,
            ...(typeof val === 'object' ? val : { label: String(val) })
        }));
    }

    // Create Nodes
    // Simple vertical layout logic
    const GAP_Y = 150;

    nodes = steps.map((step, index) => ({
        id: step.id,
        type: 'default', // Using default node type for now
        data: {
            label: (
                <div className="font-mono text-xs">
                    <strong className="block text-sm mb-1">{step.name || step.type || step.id}</strong>
                    <span className="opacity-70">{step.description || ''}</span>
                </div>
            )
        },
        position: { x: 250, y: index * GAP_Y }, // Center aligned vertically
        sourcePosition: Position.Bottom,
        targetPosition: Position.Top,
        style: {
            background: '#1a1b1e',
            color: '#fff',
            border: '1px solid #373a40',
            borderRadius: '8px',
            padding: '10px',
            width: 200
        }
    }));

    // Create Edges
    // Logic: If step has 'next' field (string or array)
    steps.forEach((step, index) => {
        // Explicit 'next'
        if (step.next) {
            const nexts = Array.isArray(step.next) ? step.next : [step.next];
            nexts.forEach((targetId: string) => {
                edges.push({
                    id: `e-${step.id}-${targetId}`,
                    source: step.id,
                    target: targetId,
                    animated: true,
                    style: { stroke: '#4dabf7' }
                });
            });
        }
        // Implicit sequential flow if no 'next' defines and it's an array
        else if (Array.isArray(wf) || (wf.steps && Array.isArray(wf.steps))) {
            if (index < steps.length - 1) {
                edges.push({
                    id: `e-${step.id}-${steps[index + 1].id}`,
                    source: step.id,
                    target: steps[index + 1].id,
                    animated: true,
                    style: { stroke: '#4dabf7' }
                });
            }
        }
    });

    return { nodes, edges };
};

export function WorkflowGraph({ workflow, interactive = false }: WorkflowGraphProps) {
    const { nodes: initialNodes, edges: initialEdges } = useMemo(() => parseWorkflow(workflow), [workflow]);

    const [nodes, , onNodesChange] = useNodesState(initialNodes);
    const [edges, , onEdgesChange] = useEdgesState(initialEdges);
    
    // Define custom node types
    const nodeTypes = {
        agent: AgentNode,
        visualization: VisualizationNode,
        summary: SummaryNode,
        insights: InsightsNode,
        professional: ProfessionalNode
    };

    return (
        <div className="w-full h-[360px] sm:h-[500px] bg-secondary/20 rounded-lg border border-border overflow-hidden">
            <ReactFlow
                nodes={nodes}
                edges={edges}
                onNodesChange={interactive ? onNodesChange : undefined}
                onEdgesChange={interactive ? onEdgesChange : undefined}
                fitView
                attributionPosition="bottom-right"
                proOptions={{ hideAttribution: true }}
                nodeTypes={nodeTypes}
            >
                <Background color="#444" gap={16} />
                <Controls showInteractive={interactive} />
            </ReactFlow>
        </div>
    );
}
