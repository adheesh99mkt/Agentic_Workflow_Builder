import { useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useAgent } from '../hooks/useAgents';
import { useExecutions, useRunAgent } from '../hooks/useExecutions';
import { Play, Activity, Clock, FileText, CheckCircle, XCircle, ChevronsLeft  } from 'lucide-react';
import { WorkflowGraph } from '../components/workflow/WorkflowGraph';

export function AgentDetails() {
    const { agentId } = useParams<{ agentId: string }>();
    const navigate = useNavigate();
    const { data: agent, isLoading: agentLoading, error: agentError } = useAgent(agentId!);
    const { data: executions } = useExecutions(agentId);
    const runAgent = useRunAgent();

    const [isRunning, setIsRunning] = useState(false);

    const handleRun = async () => {
        if (!agentId) return;
        setIsRunning(true);
        try {
            await runAgent.mutateAsync(agentId);
            // Success toast or alert?
        } catch (e) {
            alert("Failed to run agent");
        } finally {
            setIsRunning(false);
        }
    };

    if (agentLoading) return <div className="p-8">Loading agent...</div>;
    if (agentError || !agent) return <div className="p-8">Agent not found</div>;

    return (
        <div className="flex h-full flex-col">
            {/* Header */}
            <div className="border-b border-border bg-card px-4 sm:px-6 lg:px-8 py-4 sm:py-6 flex flex-col gap-4 lg:flex-row lg:justify-between lg:items-start">
                <div>
                    <button onClick={() => navigate('/agents')} className="text-muted-foreground hover:text-foreground text-sm flex items-center gap-1 mb-2">
                        <ChevronsLeft  className="w-5 h-5 text-muted-foreground group-hover:text-primary transition-colors" /> Back to Agents
                    </button>
                    <h1 className="text-xl sm:text-2xl font-bold flex items-center gap-3 flex-wrap">
                        {agent.name}
                        <span className={`px-2 py-1 rounded-full text-xs font-medium uppercase ${agent.status === 'active'
                            ? 'bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-300'
                            : 'bg-gray-100 text-gray-600 dark:bg-gray-800 dark:text-gray-300'
                            }`}>
                            {agent.status}
                        </span>
                    </h1>
                    <p className="text-muted-foreground mt-1 max-w-2xl">{agent.description}</p>
                </div>
                <button
                    onClick={handleRun}
                    disabled={isRunning || runAgent.isPending}
                    className="bg-primary text-primary-foreground px-6 h-11 rounded-md font-medium hover:opacity-90 inline-flex items-center justify-center gap-2 shadow-sm transition-all active:scale-95 disabled:opacity-50"
                >
                    {isRunning || runAgent.isPending ? (
                        <Activity className="w-4 h-4 animate-spin" />
                    ) : (
                        <Play className="w-4 h-4 fill-current" />
                    )}
                    Run Agent
                </button>
            </div>

            <div className="custom-scroll flex-1 overflow-auto p-4 sm:p-6 lg:p-8">
                <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">

                    {/* Left Column: Stats & Config */}
                    <div className="lg:col-span-2 space-y-8">
                        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
                            <div className="bg-card border border-border p-4 rounded-lg">
                                <div className="text-sm text-muted-foreground mb-1">Total Runs</div>
                                <div className="text-2xl font-bold">{executions?.length || 0}</div>
                            </div>
                            <div className="bg-card border border-border p-4 rounded-lg">
                                <div className="text-sm text-muted-foreground mb-1">Success Rate</div>
                                <div className="text-2xl font-bold">
                                    {executions?.length ? Math.round((executions.filter(e => e.status === 'COMPLETED').length / executions.length) * 100) : 0}%
                                </div>
                            </div>
                            <div className="bg-card border border-border p-4 rounded-lg">
                                <div className="text-sm text-muted-foreground mb-1">Last Run</div>
                                <div className="text-lg font-medium">
                                    {executions?.[0] ? new Date(executions[0].created_at).toLocaleDateString() : '-'}
                                </div>
                            </div>
                        </div>

                        {/* Execution History */}
                        <div className="bg-card border border-border rounded-lg overflow-hidden">
                            <div className="px-6 py-4 border-b border-border flex justify-between items-center">
                                <h3 className="font-semibold flex items-center gap-2">
                                    <Clock className="w-4 h-4" /> Recent Executions
                                </h3>
                            </div>
                            <div className="divide-y divide-border">
                                {executions?.slice(0, 10).map(exec => (
                                    <div key={exec.id} className="p-4 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3 hover:bg-muted/50">
                                        <div className="flex min-w-0 items-center gap-3">
                                            {exec.status === 'COMPLETED' ? <CheckCircle className="w-4 h-4 text-green-500" /> :
                                                exec.status === 'FAILED' ? <XCircle className="w-4 h-4 text-red-500" /> :
                                                    <Activity className="w-4 h-4 text-blue-500 animate-pulse" />}
                                            <div className="min-w-0">
                                                <div className="font-medium text-sm">{exec.status}</div>
                                                <div className="text-xs text-muted-foreground truncate">{new Date(exec.created_at).toLocaleString()}</div>
                                            </div>
                                        </div>
                                        <div className="text-left sm:text-right text-xs">
                                            <div className="text-foreground">{exec.row_count ? `${exec.row_count} rows` : '-'}</div>
                                            <div className="text-muted-foreground">{exec.execution_time_ms ? `${(exec.execution_time_ms / 1000).toFixed(2)}s` : ''}</div>
                                        </div>
                                    </div>
                                ))}
                                {executions?.length === 0 && (
                                    <div className="p-8 text-center text-muted-foreground">No executions yet.</div>
                                )}
                            </div>
                        </div>
                    </div>

                    {/* Right Column: Workflow Def */}
                    <div className="space-y-6">
                        <div className="bg-card border border-border rounded-lg p-6">
                            <h3 className="font-semibold mb-4 flex items-center gap-2">
                                <FileText className="w-4 h-4" /> Configuration
                            </h3>
                            <div className="space-y-4 text-sm">
                                <div>
                                    <label className="text-muted-foreground block text-xs uppercase mb-1">Engine Type</label>
                                    <div className="font-mono bg-secondary px-2 py-1 rounded w-fit">{agent.engine_type}</div>
                                </div>
                                <div>
                                    <label className="text-muted-foreground block text-xs uppercase mb-1">Created At</label>
                                    <div>{new Date(agent.created_at).toLocaleString()}</div>
                                </div>

                                <div className="pt-4 border-t border-border">
                                    <label className="text-muted-foreground block text-xs uppercase mb-2">Workflow Graph</label>
                                    <WorkflowGraph workflow={agent.workflow_definition} />
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    );
}
