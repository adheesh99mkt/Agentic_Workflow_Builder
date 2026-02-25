/* eslint-disable @typescript-eslint/no-explicit-any */
import { useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useAgent } from '../hooks/useAgents';
import { useExecutions, useRunAgent } from '../hooks/useExecutions';
import {
    Play, Activity, Clock, FileText, CheckCircle, XCircle, ChevronsLeft,
    TrendingUp, TrendingDown, AlertTriangle, BarChart2, Table, Lightbulb,
    ShieldAlert
} from 'lucide-react';
import { WorkflowGraph } from '../components/workflow/WorkflowGraph';

import {
    BarChart, Bar, LineChart, Line, AreaChart, Area,
    PieChart, Pie, Cell, ScatterChart, Scatter,
    XAxis, YAxis, Tooltip, Legend, CartesianGrid, ResponsiveContainer
} from 'recharts';
import type { ExecutionData, ChartSuggestion } from '../services/studio/executionService';

const CHART_COLORS = ['#6366f1', '#8b5cf6', '#06b6d4', '#10b981', '#f59e0b', '#ef4444', '#ec4899'];

// ── Smart Chart Renderer ─────────────────────────────────────────────────────
function SmartChart({ rows, suggestion }: { rows: Record<string, any>[]; suggestion: ChartSuggestion }) {
    const cfg = suggestion.config || {};
    const type = suggestion.type;

    if (!rows.length) return null;

    // Pie / Doughnut
    if (type === 'pie' || type === 'doughnut') {
        const catKey = cfg.category || Object.keys(rows[0])[0];
        const valKey = cfg.value || Object.keys(rows[0])[1];
        const pieData = rows.slice(0, 12).map(r => ({
            name: String(r[catKey] ?? ''),
            value: Number(r[valKey] ?? 0),
        }));
        return (
            <ResponsiveContainer width="100%" height={280}>
                <PieChart>
                    <Pie data={pieData} dataKey="value" nameKey="name" cx="50%" cy="50%"
                        innerRadius={type === 'doughnut' ? 60 : 0} outerRadius={110} label>
                        {pieData.map((_, i) => <Cell key={i} fill={CHART_COLORS[i % CHART_COLORS.length]} />)}
                    </Pie>
                    <Tooltip />
                    <Legend />
                </PieChart>
            </ResponsiveContainer>
        );
    }

    // Scatter
    if (type === 'scatter') {
        const xKey = cfg.xAxis || Object.keys(rows[0])[0];
        const yKey = cfg.yAxis || Object.keys(rows[0])[1];
        return (
            <ResponsiveContainer width="100%" height={280}>
                <ScatterChart>
                    <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" />
                    <XAxis dataKey={xKey} name={xKey} tick={{ fontSize: 11 }} />
                    <YAxis dataKey={yKey} name={yKey} tick={{ fontSize: 11 }} />
                    <Tooltip cursor={{ strokeDasharray: '3 3' }} />
                    <Scatter data={rows.slice(0, 200)} fill={CHART_COLORS[0]} />
                </ScatterChart>
            </ResponsiveContainer>
        );
    }

    // Area
    if (type === 'area') {
        const xKey = cfg.xAxis || Object.keys(rows[0])[0];
        const yKey = cfg.yAxis || Object.keys(rows[0])[1];
        return (
            <ResponsiveContainer width="100%" height={280}>
                <AreaChart data={rows.slice(0, 100)}>
                    <defs>
                        <linearGradient id="areaGrad" x1="0" y1="0" x2="0" y2="1">
                            <stop offset="5%" stopColor={CHART_COLORS[0]} stopOpacity={0.3} />
                            <stop offset="95%" stopColor={CHART_COLORS[0]} stopOpacity={0} />
                        </linearGradient>
                    </defs>
                    <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" />
                    <XAxis dataKey={xKey} tick={{ fontSize: 11 }} />
                    <YAxis tick={{ fontSize: 11 }} />
                    <Tooltip />
                    <Area type="monotone" dataKey={yKey} stroke={CHART_COLORS[0]} fill="url(#areaGrad)" />
                </AreaChart>
            </ResponsiveContainer>
        );
    }

    // Line
    if (type === 'line') {
        const xKey = cfg.xAxis || Object.keys(rows[0])[0];
        const yKey = cfg.yAxis || Object.keys(rows[0])[1];
        return (
            <ResponsiveContainer width="100%" height={280}>
                <LineChart data={rows.slice(0, 100)}>
                    <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" />
                    <XAxis dataKey={xKey} tick={{ fontSize: 11 }} />
                    <YAxis tick={{ fontSize: 11 }} />
                    <Tooltip />
                    <Line type="monotone" dataKey={yKey} stroke={CHART_COLORS[0]} strokeWidth={2} dot={false} />
                </LineChart>
            </ResponsiveContainer>
        );
    }

    // Bar / Column (default)
    const xKey = cfg.xAxis || Object.keys(rows[0])[0];
    const yKey = cfg.yAxis || Object.keys(rows[0])[1];
    const isHorizontal = type === 'bar' || cfg.orientation === 'horizontal';

    return (
        <ResponsiveContainer width="100%" height={280}>
            <BarChart data={rows.slice(0, 30)} layout={isHorizontal ? 'vertical' : 'horizontal'}>
                <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" />
                {isHorizontal
                    ? <><YAxis type="category" dataKey={xKey} tick={{ fontSize: 11 }} width={120} /><XAxis type="number" tick={{ fontSize: 11 }} /></>
                    : <><XAxis dataKey={xKey} tick={{ fontSize: 11 }} /><YAxis tick={{ fontSize: 11 }} /></>
                }
                <Tooltip />
                <Bar dataKey={yKey} fill={CHART_COLORS[0]} radius={[4, 4, 0, 0]} />
            </BarChart>
        </ResponsiveContainer>
    );
}

// ── Execution Results Panel ──────────────────────────────────────────────────
function ExecutionResultsPanel({ data, engineType }: { data: ExecutionData; engineType: string }) {
    const [page, setPage] = useState(0);
    const PAGE_SIZE = 20;

    const qr = data.query_results;
    const rows = qr?.rows ?? [];
    const cols = qr?.columns ?? [];
    const stats = data.stats ?? {};
    const insights = data.insights ?? [];
    const chartSuggestions = (data.chart_suggestions ?? [])
        .filter(s => s.type !== 'table' && s.type !== 'kpi_card');
    const topChart = chartSuggestions[0];

    const statEntries = Object.entries(stats);
    const pagedRows = rows.slice(page * PAGE_SIZE, (page + 1) * PAGE_SIZE);
    const totalPages = Math.ceil(rows.length / PAGE_SIZE);

    const riskScore = data.risk_score;
    const anomalyCount = data.analysis?.anomalies?.length ?? 0;
    const qualityScore = data.analysis?.data_quality?.score;

    return (
        <div className="space-y-6">
            {/* Summary */}
            {data.summary && (
                <div className="bg-primary/5 border border-primary/15 rounded-xl p-4">
                    <p className="text-sm leading-relaxed">{data.summary}</p>
                </div>
            )}

            {/* Analysis badges */}
            {engineType === 'analysis' && (riskScore !== undefined || qualityScore !== undefined || anomalyCount > 0) && (
                <div className="flex flex-wrap gap-3">
                    {riskScore !== undefined && (
                        <div className={`flex items-center gap-2 px-3 py-2 rounded-lg text-sm font-medium border ${
                            riskScore > 0.7 ? 'bg-red-500/10 border-red-500/20 text-red-500'
                            : riskScore > 0.4 ? 'bg-amber-500/10 border-amber-500/20 text-amber-500'
                            : 'bg-green-500/10 border-green-500/20 text-green-500'
                        }`}>
                            <ShieldAlert className="w-4 h-4" />
                            Risk: {(riskScore * 100).toFixed(0)}%
                        </div>
                    )}
                    {qualityScore !== undefined && (
                        <div className="flex items-center gap-2 px-3 py-2 rounded-lg text-sm font-medium border bg-secondary border-border">
                            <CheckCircle className="w-4 h-4 text-green-500" />
                            Data Quality: {(qualityScore * 100).toFixed(0)}%
                        </div>
                    )}
                    {anomalyCount > 0 && (
                        <div className="flex items-center gap-2 px-3 py-2 rounded-lg text-sm font-medium border bg-amber-500/10 border-amber-500/20 text-amber-500">
                            <AlertTriangle className="w-4 h-4" />
                            {anomalyCount} Anomalies
                        </div>
                    )}
                </div>
            )}

            {/* Stats cards — report engine */}
            {engineType === 'report' && statEntries.length > 0 && (
                <div>
                    <div className="text-xs font-bold text-muted-foreground uppercase tracking-widest mb-3">Column Stats</div>
                    <div className="grid grid-cols-2 sm:grid-cols-3 xl:grid-cols-4 gap-3">
                        {statEntries.map(([col, s]) => (
                            <div key={col} className="bg-card border border-border rounded-xl p-3 space-y-1">
                                <div className="text-[10px] text-muted-foreground uppercase tracking-wide truncate">
                                    {col.replace(/_/g, ' ')}
                                </div>
                                <div className="text-xl font-bold tabular-nums truncate">
                                    {s.total.toLocaleString()}
                                </div>
                                <div className="text-[10px] text-muted-foreground flex gap-2 flex-wrap">
                                    <span>avg {s.avg.toLocaleString()}</span>
                                    <span className="flex items-center gap-0.5">
                                        <TrendingDown className="w-2.5 h-2.5" />{s.min.toLocaleString()}
                                    </span>
                                    <span className="flex items-center gap-0.5">
                                        <TrendingUp className="w-2.5 h-2.5" />{s.max.toLocaleString()}
                                    </span>
                                </div>
                            </div>
                        ))}
                    </div>
                </div>
            )}

            {/* AI Insights — analysis engine */}
            {engineType === 'analysis' && insights.length > 0 && (
                <div>
                    <div className="text-xs font-bold text-muted-foreground uppercase tracking-widest mb-3 flex items-center gap-2">
                        <Lightbulb className="w-3.5 h-3.5" /> AI Insights
                    </div>
                    <div className="space-y-2">
                        {insights.map((insight, i) => (
                            <div key={i} className="flex gap-3 bg-card border border-border rounded-xl p-3 text-sm">
                                <span className="text-primary font-bold mt-0.5 flex-shrink-0">{i + 1}.</span>
                                <span className="leading-relaxed">{insight}</span>
                            </div>
                        ))}
                    </div>
                </div>
            )}

            {/* Chart */}
            {topChart && rows.length > 0 && (
                <div className="bg-card border border-border rounded-xl p-4">
                    <div className="flex items-center gap-2 mb-4">
                        <BarChart2 className="w-4 h-4 text-primary" />
                        <div className="min-w-0">
                            <div className="font-semibold text-sm">{topChart.title}</div>
                            {topChart.description && (
                                <div className="text-xs text-muted-foreground">{topChart.description}</div>
                            )}
                        </div>
                        <span className="ml-auto flex-shrink-0 text-[10px] font-mono text-muted-foreground bg-secondary px-1.5 py-0.5 rounded">
                            {topChart.type}
                        </span>
                    </div>
                    <SmartChart rows={rows} suggestion={topChart} />
                </div>
            )}

            {/* Data Table */}
            {cols.length > 0 && rows.length > 0 && (
                <div className="bg-card border border-border rounded-xl overflow-hidden">
                    <div className="px-4 py-3 border-b border-border flex items-center justify-between">
                        <div className="flex items-center gap-2 text-sm font-semibold">
                            <Table className="w-4 h-4 text-primary" />
                            Data ({(qr?.row_count ?? rows.length).toLocaleString()} rows)
                        </div>
                        <span className="text-xs text-muted-foreground">{cols.length} columns</span>
                    </div>
                    <div className="overflow-x-auto">
                        <table className="w-full text-xs">
                            <thead className="bg-secondary/50 border-b border-border">
                                <tr>
                                    {cols.map(col => (
                                        <th key={col}
                                            className="px-3 py-2 text-left font-semibold text-muted-foreground uppercase tracking-wide whitespace-nowrap">
                                            {col.replace(/_/g, ' ')}
                                        </th>
                                    ))}
                                </tr>
                            </thead>
                            <tbody className="divide-y divide-border">
                                {pagedRows.map((row, i) => (
                                    <tr key={i} className="hover:bg-muted/30 transition-colors">
                                        {cols.map(col => (
                                            <td key={col} className="px-3 py-2 whitespace-nowrap font-mono text-[11px]">
                                                {row[col] === null || row[col] === undefined
                                                    ? <span className="text-muted-foreground/40">—</span>
                                                    : String(row[col])
                                                }
                                            </td>
                                        ))}
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    </div>
                    {totalPages > 1 && (
                        <div className="px-4 py-3 border-t border-border flex items-center justify-between text-xs text-muted-foreground">
                            <span>Page {page + 1} / {totalPages}</span>
                            <div className="flex gap-2">
                                <button onClick={() => setPage(p => Math.max(0, p - 1))} disabled={page === 0}
                                    className="px-2 py-1 rounded border border-border hover:bg-secondary disabled:opacity-40 transition-colors">
                                    Prev
                                </button>
                                <button onClick={() => setPage(p => Math.min(totalPages - 1, p + 1))} disabled={page >= totalPages - 1}
                                    className="px-2 py-1 rounded border border-border hover:bg-secondary disabled:opacity-40 transition-colors">
                                    Next
                                </button>
                            </div>
                        </div>
                    )}
                </div>
            )}
        </div>
    );
}

// ── Main AgentDetails Page ───────────────────────────────────────────────────
export function AgentDetails() {
    const { agentId } = useParams<{ agentId: string }>();
    const navigate = useNavigate();
    const { data: agent, isLoading: agentLoading, error: agentError } = useAgent(agentId!);
    const { data: executions } = useExecutions(agentId);
    const runAgent = useRunAgent();

    const [isRunning, setIsRunning] = useState(false);
    const [lastResult, setLastResult] = useState<ExecutionData | null>(null);

    const handleRun = async () => {
        if (!agentId) return;
        setIsRunning(true);
        try {
            const execution = await runAgent.mutateAsync(agentId);
            if (execution.data) {
                setLastResult(execution.data);
            }
        } catch {
            alert('Failed to run agent');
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
                    <button onClick={() => navigate('/agents')}
                        className="text-muted-foreground hover:text-foreground text-sm flex items-center gap-1 mb-2 transition-colors">
                        <ChevronsLeft className="w-5 h-5" /> Back to Agents
                    </button>
                    <h1 className="text-xl sm:text-2xl font-bold flex items-center gap-3 flex-wrap">
                        {agent.name}
                        <span className={`px-2 py-1 rounded-full text-xs font-medium uppercase ${
                            agent.status === 'active'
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
                    {isRunning || runAgent.isPending
                        ? <Activity className="w-4 h-4 animate-spin" />
                        : <Play className="w-4 h-4 fill-current" />
                    }
                    Run Agent
                </button>
            </div>

            <div className="custom-scroll flex-1 overflow-auto p-4 sm:p-6 lg:p-8">
                <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">

                    {/* Left Column */}
                    <div className="lg:col-span-2 space-y-8">
                        {/* Summary stats */}
                        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
                            <div className="bg-card border border-border p-4 rounded-lg">
                                <div className="text-sm text-muted-foreground mb-1">Total Runs</div>
                                <div className="text-2xl font-bold">{executions?.length || 0}</div>
                            </div>
                            <div className="bg-card border border-border p-4 rounded-lg">
                                <div className="text-sm text-muted-foreground mb-1">Success Rate</div>
                                <div className="text-2xl font-bold">
                                    {executions?.length
                                        ? Math.round((executions.filter(e => e.status === 'COMPLETED').length / executions.length) * 100)
                                        : 0}%
                                </div>
                            </div>
                            <div className="bg-card border border-border p-4 rounded-lg">
                                <div className="text-sm text-muted-foreground mb-1">Last Run</div>
                                <div className="text-lg font-medium">
                                    {executions?.[0] ? new Date(executions[0].created_at).toLocaleDateString() : '-'}
                                </div>
                            </div>
                        </div>

                        {/* Results panel — appears after running */}
                        {lastResult && (
                            <div>
                                <div className="flex items-center justify-between mb-4">
                                    <h3 className="font-semibold text-base flex items-center gap-2">
                                        <BarChart2 className="w-4 h-4 text-primary" /> Last Run Results
                                    </h3>
                                    <button onClick={() => setLastResult(null)}
                                        className="text-xs text-muted-foreground hover:text-foreground transition-colors">
                                        Dismiss
                                    </button>
                                </div>
                                <ExecutionResultsPanel data={lastResult} engineType={agent.engine_type} />
                            </div>
                        )}

                        {/* Execution History */}
                        <div className="bg-card border border-border rounded-lg overflow-hidden">
                            <div className="px-6 py-4 border-b border-border flex items-center gap-2">
                                <Clock className="w-4 h-4" />
                                <h3 className="font-semibold">Recent Executions</h3>
                            </div>
                            <div className="divide-y divide-border">
                                {executions?.slice(0, 10).map(exec => (
                                    <div key={exec.id}
                                        className="p-4 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3 hover:bg-muted/50">
                                        <div className="flex min-w-0 items-center gap-3">
                                            {exec.status === 'COMPLETED'
                                                ? <CheckCircle className="w-4 h-4 text-green-500 flex-shrink-0" />
                                                : exec.status === 'FAILED'
                                                    ? <XCircle className="w-4 h-4 text-red-500 flex-shrink-0" />
                                                    : <Activity className="w-4 h-4 text-blue-500 animate-pulse flex-shrink-0" />}
                                            <div className="min-w-0">
                                                <div className="font-medium text-sm">{exec.status}</div>
                                                <div className="text-xs text-muted-foreground truncate">
                                                    {new Date(exec.created_at).toLocaleString()}
                                                </div>
                                            </div>
                                        </div>
                                        <div className="text-left sm:text-right text-xs">
                                            <div>{exec.row_count ? `${exec.row_count.toLocaleString()} rows` : '-'}</div>
                                            <div className="text-muted-foreground">
                                                {exec.execution_time_ms ? `${(exec.execution_time_ms / 1000).toFixed(2)}s` : ''}
                                            </div>
                                        </div>
                                    </div>
                                ))}
                                {executions?.length === 0 && (
                                    <div className="p-8 text-center text-muted-foreground">
                                        No executions yet. Click "Run Agent" to see results here.
                                    </div>
                                )}
                            </div>
                        </div>
                    </div>

                    {/* Right Column */}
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
