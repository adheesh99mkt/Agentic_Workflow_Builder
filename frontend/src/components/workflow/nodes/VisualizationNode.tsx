import React from 'react';
import { Handle, Position, NodeProps } from 'reactflow';
import { BarChart2, Activity, CheckCircle, XCircle, AlertTriangle } from 'lucide-react';

interface VisualizationNodeData {
  label: string;
  status: 'pending' | 'running' | 'completed' | 'failed';
  description?: string;
}

const VisualizationNode: React.FC<NodeProps<{ data: VisualizationNodeData }>> = ({ data }) => {
  const getStatusColor = (status: string) => {
    switch (status) {
      case 'completed': return 'bg-green-500';
      case 'running': return 'bg-blue-500 animate-pulse';
      case 'failed': return 'bg-red-500';
      case 'pending': 
      default: return 'bg-gray-500';
    }
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'completed': return <CheckCircle className="w-4 h-4 text-green-500" />;
      case 'failed': return <XCircle className="w-4 h-4 text-red-500" />;
      case 'running': return <Activity className="w-4 h-4 text-blue-500 animate-spin" />;
      case 'pending': 
      default: return <AlertTriangle className="w-4 h-4 text-gray-500" />;
    }
  };

  return (
    <div className="bg-card border border-border rounded-md p-4 shadow-lg min-w-[220px]">
      <Handle type="target" position={Position.Top} isConnectable={true} />
      
      <div className="flex items-start justify-between gap-2 mb-2">
        <div className="flex items-center gap-2">
          <div className="p-1.5 rounded-md bg-purple-500/10 text-purple-500">
            <BarChart2 className="w-4 h-4" />
          </div>
          <span className="font-semibold text-sm truncate max-w-[120px]">{data.data.label}</span>
        </div>
        <div className={`w-3 h-3 rounded-md ${getStatusColor(data.data.status)}`}></div>
      </div>
      
      <div className="flex items-center gap-2 mb-2">
        <span className="text-xs px-2 py-1 rounded-md bg-secondary text-muted-foreground capitalize">
          visualization
        </span>
        <div className="ml-auto">
          {getStatusIcon(data.data.status)}
        </div>
      </div>
      
      {data.data.description && (
        <div className="text-xs text-muted-foreground mt-2 line-clamp-2">
          {data.data.description}
        </div>
      )}
      
      <Handle type="source" position={Position.Bottom} isConnectable={true} />
    </div>
  );
};

export default VisualizationNode;