import { useExecutions } from '../hooks/useExecutions';
import { Play, CheckCircle, XCircle, Clock } from 'lucide-react';

export function Executions() {
    const { data: executions, isLoading, error } = useExecutions();

    if (isLoading) return <div className="p-4 sm:p-6 lg:p-8 max-w-7xl mx-auto">Loading executions...</div>;
    if (error) return <div className="p-4 sm:p-6 lg:p-8 max-w-7xl mx-auto text-red-500">Error loading executions</div>;

    const getStatusIcon = (status: string) => {
        switch (status) {
            case 'COMPLETED': return <CheckCircle className="w-5 h-5 text-green-500" />;
            case 'FAILED': return <XCircle className="w-5 h-5 text-red-500" />;
            case 'RUNNING': return <Play className="w-5 h-5 text-blue-500 animate-pulse" />;
            default: return <Clock className="w-5 h-5 text-gray-500" />;
        }
    };

    return (
        <div className="p-4 sm:p-6 lg:p-8 max-w-7xl mx-auto">
            <h1 className="text-2xl sm:text-3xl font-bold mb-6 sm:mb-8">Execution History</h1>

            <div className="custom-scroll bg-card border border-border rounded-md overflow-x-auto">
                <table className="w-full min-w-[640px] text-sm text-left">
                    <thead className="bg-secondary text-muted-foreground font-medium border-b border-border">
                        <tr>
                            <th className="px-4 sm:px-6 py-3 whitespace-nowrap">Status</th>
                            <th className="px-4 sm:px-6 py-3 whitespace-nowrap">Agent ID</th>
                            <th className="px-4 sm:px-6 py-3 whitespace-nowrap">Rows</th>
                            <th className="px-4 sm:px-6 py-3 whitespace-nowrap">Duration</th>
                            <th className="px-4 sm:px-6 py-3 whitespace-nowrap">Date</th>
                        </tr>
                    </thead>
                    <tbody className="divide-y divide-border">
                        {executions?.map((exec) => (
                            <tr key={exec.id} className="hover:bg-muted/50 transition-colors">
                                <td className="px-4 sm:px-6 py-4 flex items-center gap-2 font-medium whitespace-nowrap">
                                    {getStatusIcon(exec.status)}
                                    <span>{exec.status}</span>
                                </td>
                                <td className="px-4 sm:px-6 py-4 font-mono text-xs opacity-70 whitespace-nowrap">
                                    {exec.agent_id}
                                </td>
                                <td className="px-4 sm:px-6 py-4 whitespace-nowrap">
                                    {exec.row_count !== null ? exec.row_count?.toLocaleString() : '-'}
                                </td>
                                <td className="px-4 sm:px-6 py-4 whitespace-nowrap">
                                    {exec.execution_time_ms ? `${(exec.execution_time_ms / 1000).toFixed(2)}s` : '-'}
                                </td>
                                <td className="px-4 sm:px-6 py-4 text-muted-foreground whitespace-nowrap">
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
