import React from 'react';
import { useExecutions } from '../hooks/useExecutions';
import { Play, CheckCircle, XCircle, Clock, AlertTriangle } from 'lucide-react';

export function Executions() {
    const { data: executions, isLoading, error } = useExecutions();

    if (isLoading) return <div className="p-8">Loading executions...</div>;
    if (error) return <div className="p-8 text-red-500">Error loading executions</div>;

    const getStatusIcon = (status: string) => {
        switch (status) {
            case 'COMPLETED': return <CheckCircle className="w-5 h-5 text-green-500" />;
            case 'FAILED': return <XCircle className="w-5 h-5 text-red-500" />;
            case 'RUNNING': return <Play className="w-5 h-5 text-blue-500 animate-pulse" />;
            default: return <Clock className="w-5 h-5 text-gray-500" />;
        }
    };

    return (
        <div className="p-8">
            <h1 className="text-3xl font-bold mb-8">Execution History</h1>

            <div className="bg-card border border-border rounded-lg overflow-hidden">
                <table className="w-full text-sm text-left">
                    <thead className="bg-secondary text-muted-foreground font-medium border-b border-border">
                        <tr>
                            <th className="px-6 py-3">Status</th>
                            <th className="px-6 py-3">Agent ID</th>
                            <th className="px-6 py-3">Rows</th>
                            <th className="px-6 py-3">Duration</th>
                            <th className="px-6 py-3">Date</th>
                        </tr>
                    </thead>
                    <tbody className="divide-y divide-border">
                        {executions?.map((exec) => (
                            <tr key={exec.id} className="hover:bg-muted/50 transition-colors">
                                <td className="px-6 py-4 flex items-center gap-2 font-medium">
                                    {getStatusIcon(exec.status)}
                                    <span>{exec.status}</span>
                                </td>
                                <td className="px-6 py-4 font-mono text-xs opacity-70">
                                    {exec.agent_id}
                                </td>
                                <td className="px-6 py-4">
                                    {exec.row_count !== null ? exec.row_count?.toLocaleString() : '-'}
                                </td>
                                <td className="px-6 py-4">
                                    {exec.execution_time_ms ? `${(exec.execution_time_ms / 1000).toFixed(2)}s` : '-'}
                                </td>
                                <td className="px-6 py-4 text-muted-foreground">
                                    {new Date(exec.created_at).toLocaleString()}
                                </td>
                            </tr>
                        ))}
                        {executions?.length === 0 && (
                            <tr>
                                <td colSpan={5} className="px-6 py-8 text-center text-muted-foreground">
                                    No executions found.
                                </td>
                            </tr>
                        )}
                    </tbody>
                </table>
            </div>
        </div>
    );
}
