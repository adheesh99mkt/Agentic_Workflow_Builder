/* eslint-disable @typescript-eslint/no-explicit-any */
import { useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useAgent } from '../hooks/useAgents';
import { useExecutions, useRunAgent } from '../hooks/useExecutions';
import {
    Play, Activity, FileText, CheckCircle, XCircle, ChevronsLeft,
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
import Loader from '../components/ui/loader';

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
            <ResponsiveContainer width="100%" height={300}>
                <PieChart margin={{ top: 10, right: 30, left: 20, bottom: 20 }}>
                    <Pie data={pieData} dataKey="value" nameKey="name" cx="50%" cy="50%"
                        innerRadius={type === 'doughnut' ? 60 : 0} outerRadius={110} label={({ name, percent }) => `${name} ${percent ? (percent * 100).toFixed(0) : '0'}%`}>
                        {pieData.map((_, i) => <Cell key={i} fill={CHART_COLORS[i % CHART_COLORS.length]} />)}
                    </Pie>
                    <Tooltip formatter={(value) => [Number(value).toLocaleString(), 'Value']} />
                    <Legend layout="horizontal" verticalAlign="bottom" align="center" />
                </PieChart>
            </ResponsiveContainer>
        );
    }

    // Scatter
    if (type === 'scatter') {
        const xKey = cfg.xAxis || Object.keys(rows[0])[0];
        const yKey = cfg.yAxis || Object.keys(rows[0])[1];
        return (
            <ResponsiveContainer width="100%" height={300}>
                <ScatterChart margin={{ top: 20, right: 20, bottom: 20, left: 20 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" />
                    <XAxis 
                        dataKey={xKey} 
                        name={xKey} 
                        tick={{ fontSize: 11 }} 
                        tickFormatter={(value) => typeof value === 'number' ? value.toLocaleString() : value}
                    />
                    <YAxis 
                        dataKey={yKey} 
                        name={yKey} 
                        tick={{ fontSize: 11 }} 
                        tickFormatter={(value) => typeof value === 'number' ? value.toLocaleString() : value}
                    />
                    <Tooltip 
                        formatter={(value) => [Number(value).toLocaleString(), 'Value']}
                        labelFormatter={(label) => `${xKey}: ${label}`}
                    />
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
            <ResponsiveContainer width="100%" height={300}>
                <AreaChart data={rows.slice(0, 100)} margin={{ top: 10, right: 30, left: 20, bottom: 20 }}>
                    <defs>
                        <linearGradient id="areaGrad" x1="0" y1="0" x2="0" y2="1">
                            <stop offset="5%" stopColor={CHART_COLORS[0]} stopOpacity={0.3} />
                            <stop offset="95%" stopColor={CHART_COLORS[0]} stopOpacity={0} />
                        </linearGradient>
                    </defs>
                    <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" />
                    <XAxis 
                        dataKey={xKey} 
                        tick={{ fontSize: 11 }} 
                        tickFormatter={(value) => typeof value === 'number' ? value.toLocaleString() : value}
                    />
                    <YAxis 
                        tick={{ fontSize: 11 }} 
                        tickFormatter={(value) => typeof value === 'number' ? value.toLocaleString() : value}
                    />
                    <Tooltip formatter={(value) => [Number(value).toLocaleString(), yKey]} />
                    <Area 
                        type="monotone" 
                        dataKey={yKey} 
                        stroke={CHART_COLORS[0]} 
                        fill="url(#areaGrad)" 
                        strokeWidth={2}
                        dot={{ r: 2 }}
                        activeDot={{ r: 6 }}
                    />
                </AreaChart>
            </ResponsiveContainer>
        );
    }

    // Line
    if (type === 'line') {
        const xKey = cfg.xAxis || Object.keys(rows[0])[0];
        const yKey = cfg.yAxis || Object.keys(rows[0])[1];
        return (
            <ResponsiveContainer width="100%" height={300}>
                <LineChart data={rows.slice(0, 100)} margin={{ top: 10, right: 30, left: 20, bottom: 20 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" />
                    <XAxis 
                        dataKey={xKey} 
                        tick={{ fontSize: 11 }} 
                        tickFormatter={(value) => typeof value === 'number' ? value.toLocaleString() : value}
                    />
                    <YAxis 
                        tick={{ fontSize: 11 }} 
                        tickFormatter={(value) => typeof value === 'number' ? value.toLocaleString() : value}
                    />
                    <Tooltip formatter={(value) => [Number(value).toLocaleString(), yKey]} />
                    <Line 
                        type="monotone" 
                        dataKey={yKey} 
                        stroke={CHART_COLORS[0]} 
                        strokeWidth={2} 
                        dot={{ r: 4, strokeWidth: 0, fill: CHART_COLORS[0] }}
                        activeDot={{ r: 6, stroke: '#fff', strokeWidth: 2 }}
                    />
                </LineChart>
            </ResponsiveContainer>
        );
    }

    // Bar / Column (default)
    const xKey = cfg.xAxis || Object.keys(rows[0])[0];
    const yKey = cfg.yAxis || Object.keys(rows[0])[1];
    const isHorizontal = type === 'bar' || cfg.orientation === 'horizontal';

    return (
        <ResponsiveContainer width="100%" height={300}>
            <BarChart 
                data={rows.slice(0, 30)} 
                layout={isHorizontal ? 'vertical' : 'horizontal'}
                margin={{ top: 10, right: 30, left: 20, bottom: 20 }}
            >
                <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" />
                {isHorizontal ? (
                    <>
                        <YAxis 
                            type="category" 
                            dataKey={xKey} 
                            tick={{ fontSize: 11 }} 
                            width={120} 
                            tickFormatter={(value) => String(value).length > 15 ? String(value).substring(0, 12) + '...' : value}
                        />
                        <XAxis 
                            type="number" 
                            tick={{ fontSize: 11 }} 
                            tickFormatter={(value) => Number(value).toLocaleString()}
                        />
                    </>
                ) : (
                    <>
                        <XAxis 
                            dataKey={xKey} 
                            tick={{ fontSize: 11 }} 
                            angle={-45} 
                            textAnchor="end" 
                            height={70}
                            tickFormatter={(value) => String(value).length > 10 ? String(value).substring(0, 8) + '...' : value}
                        />
                        <YAxis 
                            tick={{ fontSize: 11 }} 
                            tickFormatter={(value) => Number(value).toLocaleString()}
                        />
                    </>
                )}
                <Tooltip 
                    formatter={(value) => [Number(value).toLocaleString(), yKey]}
                    labelFormatter={(label) => `${xKey}: ${label}`}
                />
                <Bar 
                    dataKey={yKey} 
                    fill={CHART_COLORS[0]} 
                    radius={[4, 4, 0, 0]} 
                    barSize={isHorizontal ? 16 : undefined}
                />
            </BarChart>
        </ResponsiveContainer>
    );
}

// ── Execution Results Panel ──────────────────────────────────────────────────
function ExecutionResultsPanel({ data, engineType }: { data: ExecutionData; engineType: string }) {
    const [page, setPage] = useState(0);
    const [showAllCharts, setShowAllCharts] = useState(false);
    const PAGE_SIZE = 20;

    const qr = data.query_results;
    const rows = qr?.rows ?? [];
    const cols = qr?.columns ?? [];
    const stats = data.stats ?? {};
    const insights = data.insights ?? [];
    const chartSuggestions = (data.chart_suggestions ?? [])
        .filter(s => s.type !== 'table' && s.type !== 'kpi_card');
    
    const visibleCharts = showAllCharts ? chartSuggestions : [chartSuggestions[0]].filter(Boolean);

    const statEntries = Object.entries(stats);
    const pagedRows = rows.slice(page * PAGE_SIZE, (page + 1) * PAGE_SIZE);
    const totalPages = Math.ceil(rows.length / PAGE_SIZE);

    const riskScore = data.risk_score;
    const anomalyCount = data.analysis?.anomalies?.length ?? 0;
    const qualityScore = data.analysis?.data_quality?.score;
    
    // Export functions
    const exportData = (format: 'csv' | 'json' | 'xlsx') => {
        if (!rows.length || !cols.length) return;
        
        if (format === 'csv') {
            const csvContent = [
                cols.join(','),
                ...rows.map(row => cols.map(col => {
                    const value = row[col] ?? '';
                    // Escape commas and wrap in quotes if needed
                    return typeof value === 'string' && value.includes(',') ? `"\${value}"` : value;
                }).join(','))
            ].join('\n');
            
            const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
            const link = document.createElement('a');
            const url = URL.createObjectURL(blob);
            link.setAttribute('href', url);
            link.setAttribute('download', `agent-results-\${Date.now()}.csv`);
            link.style.visibility = 'hidden';
            document.body.appendChild(link);
            link.click();
            document.body.removeChild(link);
        } else if (format === 'json') {
            const jsonData = JSON.stringify(rows, null, 2);
            const blob = new Blob([jsonData], { type: 'application/json' });
            const link = document.createElement('a');
            const url = URL.createObjectURL(blob);
            link.setAttribute('href', url);
            link.setAttribute('download', `agent-results-\${Date.now()}.json`);
            link.style.visibility = 'hidden';
            document.body.appendChild(link);
            link.click();
            document.body.removeChild(link);
        }
    };

    return (
        <div className="space-y-6">
            {/* Summary */}
            {data.summary && (
                <div className="bg-primary/5 border border-primary/15 rounded-md p-4">
                    <p className="text-sm leading-relaxed">{data.summary}</p>
                </div>
            )}

            {/* Analysis badges */}
            {engineType === 'analysis' && (riskScore !== undefined || qualityScore !== undefined || anomalyCount > 0) && (
                <div className="flex flex-wrap gap-3">
                    {riskScore !== undefined && (
                        <div className={`flex items-center gap-2 px-3 py-2 rounded-md text-sm font-medium border ${
                            riskScore > 0.7 ? 'bg-red-500/10 border-red-500/20 text-red-500'
                            : riskScore > 0.4 ? 'bg-amber-500/10 border-amber-500/20 text-amber-500'
                            : 'bg-green-500/10 border-green-500/20 text-green-500'
                        }`}>
                            <ShieldAlert className="w-4 h-4" />
                            Risk: {(riskScore * 100).toFixed(0)}%
                        </div>
                    )}
                    {qualityScore !== undefined && (
                        <div className="flex items-center gap-2 px-3 py-2 rounded-md text-sm font-medium border bg-secondary border-border">
                            <CheckCircle className="w-4 h-4 text-green-500" />
                            Data Quality: {(qualityScore * 100).toFixed(0)}%
                        </div>
                    )}
                    {anomalyCount > 0 && (
                        <div className="flex items-center gap-2 px-3 py-2 rounded-md text-sm font-medium border bg-amber-500/10 border-amber-500/20 text-amber-500">
                            <AlertTriangle className="w-4 h-4" />
                            {anomalyCount} Anomalies
                        </div>
                    )}
                </div>
            )}

            {/* Stats cards — report engine */}
            {engineType === 'report' && statEntries.length > 0 && (
                <div>
                    <div className="flex items-center justify-between mb-3">
                        <div className="text-xs font-bold text-muted-foreground uppercase tracking-widest">Column Stats</div>
                        <div className="text-xs text-muted-foreground">
                            {qr?.row_count ?? rows.length} rows • {cols.length} cols
                        </div>
                    </div>
                    <div className="grid grid-cols-2 sm:grid-cols-3 xl:grid-cols-4 gap-3">
                        {statEntries.map(([col, s]) => (
                            <div key={col} className="bg-card border border-border rounded-md p-3 space-y-1">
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
                            <div key={i} className="flex gap-3 bg-card border border-border rounded-md p-3 text-sm">
                                <span className="text-primary font-bold mt-0.5 flex-shrink-0">{i + 1}.</span>
                                <span className="leading-relaxed">{insight}</span>
                            </div>
                        ))}
                    </div>
                </div>
            )}

            {/* Charts Section */}
            {chartSuggestions.length > 0 && rows.length > 0 && (
                <div className="bg-card border border-border rounded-lg p-4">
                    <div className="flex items-center justify-between mb-4">
                        <div className="flex items-center gap-2">
                            <BarChart2 className="w-4 h-4 text-primary" />
                            <div>
                                <div className="font-semibold text-sm">Visualizations</div>
                                <div className="text-xs text-muted-foreground">
                                    {visibleCharts.length} of {chartSuggestions.length} charts
                                </div>
                            </div>
                        </div>
                        <div className="flex items-center gap-2">
                            {chartSuggestions.length > 1 && (
                                <button 
                                    onClick={() => setShowAllCharts(!showAllCharts)}
                                    className="text-xs px-2 py-1 rounded border border-border hover:bg-secondary transition-colors"
                                >
                                    {showAllCharts ? 'Show Less' : 'Show All'}
                                </button>
                            )}
                            <button 
                                onClick={() => exportData('json')}
                                className="text-xs px-2 py-1 rounded border border-border hover:bg-secondary transition-colors flex items-center gap-1"
                            >
                                Export Data
                            </button>
                        </div>
                    </div>
                    
                    <div className="space-y-6">
                        {visibleCharts.map((chart, index) => (
                            <div key={index} className="p-4 bg-white/50 dark:bg-black/10 rounded-md">
                                <div className="flex items-center gap-2 mb-3">
                                    <div className="min-w-0">
                                        <div className="font-semibold text-sm">{chart.title}</div>
                                        {chart.description && (
                                            <div className="text-xs text-muted-foreground">{chart.description}</div>
                                        )}
                                    </div>
                                    <span className="ml-auto flex-shrink-0 text-[10px] font-mono text-muted-foreground bg-secondary px-1.5 py-0.5 rounded-md">
                                        {chart.type}
                                    </span>
                                </div>
                                <SmartChart rows={rows} suggestion={chart} />
                            </div>
                        ))}
                    </div>
                </div>
            )}

            {/* Data Table */}
            {cols.length > 0 && rows.length > 0 && (
                <div className="bg-card border border-border rounded-lg overflow-hidden">
                    <div className="px-4 py-3 border-b border-border flex items-center justify-between">
                        <div className="flex items-center gap-2 text-sm font-semibold">
                            <Table className="w-4 h-4 text-primary" />
                            Raw Data
                        </div>
                        <div className="flex items-center gap-2">
                            <span className="text-xs text-muted-foreground">
                                {qr?.row_count ?? rows.length} rows • {cols.length} cols
                            </span>
                            <button 
                                onClick={() => exportData('csv')}
                                className="text-xs px-2 py-1 rounded border border-border hover:bg-secondary transition-colors"
                            >
                                Export CSV
                            </button>
                        </div>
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
                                    className="px-2 py-1 rounded-md border border-border hover:bg-secondary disabled:opacity-40 transition-colors">
                                    Prev
                                </button>
                                <button onClick={() => setPage(p => Math.min(totalPages - 1, p + 1))} disabled={page >= totalPages - 1}
                                    className="px-2 py-1 rounded-md border border-border hover:bg-secondary disabled:opacity-40 transition-colors">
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

    if (agentLoading) return <Loader message="Loading agents..." submessage="Please wait..." />
;
    if (agentError || !agent) return <div className="p-8">Agent not found</div>;

    return (
        <div className="flex h-full flex-col">
            {/* Header */}
            <div className="border-b border-border bg-card px-4 sm:px-6 lg:px-8 py-3 flex flex-col sm:flex-row sm:justify-between sm:items-center gap-3">
                <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-2 mb-1">
                        <button onClick={() => navigate('/agents')}
                            className="text-muted-foreground hover:text-foreground text-sm flex items-center gap-1 transition-colors">
                            <ChevronsLeft className="w-4 h-4" /> Back
                        </button>
                        <span className="text-muted-foreground text-sm hidden sm:block">/</span>
                        <span className="text-muted-foreground text-sm truncate">Agents</span>
                    </div>
                    <div className="flex items-center gap-2 flex-wrap">
                        <h1 className="text-lg sm:text-xl font-bold truncate max-w-[200px] sm:max-w-md">
                            {agent.name}
                        </h1>
                        <span className={`px-2 py-1 rounded-md text-xs font-medium uppercase ${
                            agent.status === 'active'
                                ? 'bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-300'
                                : 'bg-gray-100 text-gray-600 dark:bg-gray-800 dark:text-gray-300'
                        }`}>
                            {agent.status}
                        </span>
                    </div>
                    <p className="text-muted-foreground text-sm mt-1 truncate max-w-full sm:max-w-2xl">{agent.description}</p>
                </div>
                <button
                    onClick={handleRun}
                    disabled={isRunning || runAgent.isPending}
                    className="bg-primary text-primary-foreground px-4 py-2 h-10 rounded-md font-medium hover:opacity-90 inline-flex items-center justify-center gap-2 shadow-sm transition-all active:scale-95 disabled:opacity-50 whitespace-nowrap self-end sm:self-auto"
                >
                    {isRunning || runAgent.isPending
                        ? <Activity className="w-4 h-4 animate-spin" />
                        : <Play className="w-4 h-4 fill-current" />
                    }
                    Run Agent
                </button>
            </div>

            <div className="custom-scroll flex-1 overflow-auto p-4 sm:p-6 lg:p-8">
                {/* 2-Partition Layout: Workflow Graph | Output Visualization */}
                <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 h-full">
                    
                    {/* Left Partition: Workflow Graph */}
                    <div className="bg-card border border-border rounded-md p-6 h-full flex flex-col">
                        <div className="flex items-center justify-between mb-6">
                            <h3 className="font-semibold text-lg flex items-center gap-2">
                                <FileText className="w-5 h-5 text-primary" /> Workflow Graph
                            </h3>
                            <div className="text-xs text-muted-foreground bg-secondary px-2 py-1 rounded-md">
                                {agent.engine_type}
                            </div>
                        </div>
                        <div className="flex-1 min-h-0">
                            <WorkflowGraph workflow={agent.workflow_definition} interactive={true} />
                        </div>
                        <div className="mt-4 pt-4 border-t border-border text-sm text-muted-foreground">
                            <div className="grid grid-cols-2 gap-4">
                                <div>
                                    <div className="text-xs uppercase tracking-wide mb-1">Total Runs</div>
                                    <div className="font-bold text-lg">{executions?.length || 0}</div>
                                </div>
                                <div>
                                    <div className="text-xs uppercase tracking-wide mb-1">Success Rate</div>
                                    <div className="font-bold text-lg">
                                        {executions?.length
                                            ? Math.round((executions.filter(e => e.status === 'COMPLETED').length / executions.length) * 100)
                                            : 0}%
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div>

                    {/* Right Partition: Output Visualization */}
                    <div className="bg-card border border-border rounded-md p-6 h-full flex flex-col">
                        <div className="flex items-center justify-between mb-6">
                            <h3 className="font-semibold text-lg flex items-center gap-2">
                                <BarChart2 className="w-5 h-5 text-primary" /> Output & Visualization
                            </h3>
                            <div className="text-xs text-muted-foreground">
                                {lastResult ? 'Results Ready' : 'Run agent to see output'}
                            </div>
                        </div>
                        
                        <div className="flex-1 min-h-0 overflow-y-auto custom-scroll">
                            {/* Results panel — appears after running */}
                            {lastResult ? (
                                <div className="space-y-6">
                                    <ExecutionResultsPanel data={lastResult} engineType={agent.engine_type} />
                                </div>
                            ) : (
                                <div className="h-full flex flex-col items-center justify-center text-center text-muted-foreground">
                                    <div className="p-6 bg-secondary/50 rounded-full mb-4">
                                        <BarChart2 className="w-12 h-12 opacity-30" />
                                    </div>
                                    <h4 className="font-medium mb-2">No Results Yet</h4>
                                    <p className="text-sm max-w-md">
                                        Run the agent to see visualization charts, data tables, and insights appear here.
                                    </p>
                                    <button
                                        onClick={handleRun}
                                        disabled={isRunning || runAgent.isPending}
                                        className="mt-4 bg-primary text-primary-foreground px-4 py-2 rounded-md font-medium hover:opacity-90 inline-flex items-center gap-2 transition-all disabled:opacity-50"
                                    >
                                        {isRunning || runAgent.isPending
                                            ? <Activity className="w-4 h-4 animate-spin" />
                                            : <Play className="w-4 h-4" />
                                        }
                                        Run Agent Now
                                    </button>
                                </div>
                            )}
                        </div>
                        
                        {/* Recent Executions Summary */}
                        {executions && executions.length > 0 && (
                            <div className="mt-6 pt-4 border-t border-border">
                                <div className="text-xs font-semibold text-muted-foreground uppercase tracking-wider mb-3">
                                    Recent Executions
                                </div>
                                <div className="space-y-2 max-h-32 overflow-y-auto">
                                    {executions.slice(0, 5).map(exec => (
                                        <div key={exec.id} className="flex items-center justify-between text-xs p-2 rounded bg-secondary/30">
                                            <div className="flex items-center gap-2">
                                                {exec.status === 'COMPLETED' ? (
                                                    <CheckCircle className="w-3 h-3 text-green-500" />
                                                ) : exec.status === 'FAILED' ? (
                                                    <XCircle className="w-3 h-3 text-red-500" />
                                                ) : (
                                                    <Activity className="w-3 h-3 text-blue-500 animate-pulse" />
                                                )}
                                                <span className="truncate max-w-[120px]">{new Date(exec.created_at).toLocaleTimeString()}</span>
                                            </div>
                                            <div className="text-muted-foreground">
                                                {exec.row_count ? `${exec.row_count} rows` : '—'}
                                            </div>
                                        </div>
                                    ))}
                                </div>
                            </div>
                        )}
                    </div>
                </div>
            </div>
        </div>
    );
}
