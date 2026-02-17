/**
 * Consumers Page
 * Platform Admin - View and manage all consumer workspaces (B2B customers)
 */

import { useMemo, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useConsumers } from '../hooks/useConsumers';
import { Table, Badge, Button } from '../components/ui';
import { ColumnDef } from '@tanstack/react-table';
import { Consumer } from '../services/administration/consumersService';
import {
    Building2,
    Plus,
    Database,
    Users,
    Activity,
    TrendingUp,
    ExternalLink,
    Settings
} from 'lucide-react';


export function Consumers() {
    const navigate = useNavigate();
    const { data: consumers, isLoading, error } = useConsumers();
    const [selectedConsumer, setSelectedConsumer] = useState<Consumer | null>(null);

    // Calculate metrics
    const metrics = useMemo(() => {
        if (!consumers) return null;

        const totalConsumers = consumers.length;
        const activeConsumers = consumers.filter(c => c.status === 'active').length;
        const totalWorkspaces = consumers.reduce((sum, c) => sum + c.workspace_count, 0);
        const utilizationRate = consumers.length > 0
            ? Math.round((totalWorkspaces / consumers.reduce((sum, c) => sum + c.max_workspaces, 0)) * 100)
            : 0;

        return {
            totalConsumers,
            activeConsumers,
            totalWorkspaces,
            utilizationRate,
        };
    }, [consumers]);

    // Table columns definition
    const columns: ColumnDef<Consumer>[] = useMemo(() => [
        {
            accessorKey: 'name',
            header: 'Consumer Name',
            cell: ({ row }) => (
                <div className="flex items-center gap-3">
                    <div className="w-10 h-10 rounded-lg bg-gradient-to-br from-primary/20 to-primary/10 flex items-center justify-center font-bold text-sm">
                        {row.original.name.charAt(0)}
                    </div>
                    <div className="flex flex-col">
                        <span className="font-semibold text-sm">{row.original.name}</span>
                        <span className="text-xs text-muted-foreground font-mono">/{row.original.slug}</span>
                    </div>
                </div>
            ),
        },
        {
            accessorKey: 'status',
            header: 'Status',
            cell: ({ row }) => {
                const status = row.original.status;
                return (
                    <Badge
                        variant={status === 'active' ? 'success' : status === 'inactive' ? 'secondary' : 'warning'}
                        className="capitalize"
                    >
                        {status}
                    </Badge>
                );
            },
        },
        {
            accessorKey: 'db_type',
            header: 'Database',
            cell: ({ row }) => (
                <div className="flex items-center gap-2">
                    <Database className="w-4 h-4 text-muted-foreground" />
                    <span className="capitalize font-medium">{row.original.db_type}</span>
                </div>
            ),
        },
        {
            accessorKey: 'workspace_count',
            header: 'Workspaces',
            cell: ({ row }) => (
                <div className="flex items-center gap-2">
                    <Users className="w-4 h-4 text-muted-foreground" />
                    <span className="font-medium">
                        {row.original.workspace_count} / {row.original.max_workspaces}
                    </span>
                </div>
            ),
        },
        {
            accessorKey: 'created_at',
            header: 'Created',
            cell: ({ row }) => (
                <span className="text-sm text-muted-foreground">
                    {new Date(row.original.created_at).toLocaleDateString('en-US', {
                        year: 'numeric',
                        month: 'short',
                        day: 'numeric',
                    })}
                </span>
            ),
        },
        {
            id: 'actions',
            header: 'Actions',
            cell: ({ row }) => (
                <div className="flex items-center gap-2">
                    <Button
                        variant="outline"
                        size="sm"
                        onClick={(e) => {
                            e.stopPropagation();
                            navigate(`/consumers/${row.original.id}`);
                        }}
                    >
                        <ExternalLink className="w-4 h-4 mr-1" />
                        View
                    </Button>
                    <Button
                        variant="ghost"
                        size="sm"
                        onClick={(e) => {
                            e.stopPropagation();
                            setSelectedConsumer(row.original);
                        }}
                    >
                        <Settings className="w-4 h-4" />
                    </Button>
                </div>
            ),
        },
    ], [navigate]);

    return (
        <div className="p-4 sm:p-6 lg:p-8 max-w-7xl mx-auto space-y-8">
            {/* Header */}
            <header className="flex flex-col sm:flex-row justify-between sm:items-end gap-4">
                <div>
                    <h1 className="text-2xl sm:text-3xl font-bold flex items-center gap-3">
                        <Building2 className="w-8 h-8 text-primary" />
                        Consumer Management
                    </h1>
                    <p className="text-muted-foreground mt-2">
                        Manage B2B customers and their workspace configurations
                    </p>
                </div>
                <Button className="h-11 flex items-center gap-2">
                    <Plus className="w-4 h-4" />
                    New Consumer
                </Button>
            </header>

            {/* Metrics */}
            {metrics && (
                <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
                    <div className="bg-card border border-border rounded-xl p-5 flex items-start gap-4">
                        <div className="p-3 bg-primary/10 rounded-lg">
                            <Building2 className="w-5 h-5 text-primary" />
                        </div>
                        <div className="flex-1">
                            <div className="text-xs text-muted-foreground font-semibold uppercase tracking-wide mb-1">
                                Total Consumers
                            </div>
                            <div className="text-2xl font-bold">{metrics.totalConsumers}</div>
                        </div>
                    </div>

                    <div className="bg-card border border-border rounded-xl p-5 flex items-start gap-4">
                        <div className="p-3 bg-green-500/10 rounded-lg">
                            <Activity className="w-5 h-5 text-green-600 dark:text-green-500" />
                        </div>
                        <div className="flex-1">
                            <div className="text-xs text-muted-foreground font-semibold uppercase tracking-wide mb-1">
                                Active Status
                            </div>
                            <div className="text-2xl font-bold">{metrics.activeConsumers}</div>
                        </div>
                    </div>

                    <div className="bg-card border border-border rounded-xl p-5 flex items-start gap-4">
                        <div className="p-3 bg-blue-500/10 rounded-lg">
                            <Users className="w-5 h-5 text-blue-600 dark:text-blue-500" />
                        </div>
                        <div className="flex-1">
                            <div className="text-xs text-muted-foreground font-semibold uppercase tracking-wide mb-1">
                                Total Workspaces
                            </div>
                            <div className="text-2xl font-bold">{metrics.totalWorkspaces}</div>
                        </div>
                    </div>

                    <div className="bg-card border border-border rounded-xl p-5 flex items-start gap-4">
                        <div className="p-3 bg-purple-500/10 rounded-lg">
                            <TrendingUp className="w-5 h-5 text-purple-600 dark:text-purple-500" />
                        </div>
                        <div className="flex-1">
                            <div className="text-xs text-muted-foreground font-semibold uppercase tracking-wide mb-1">
                                Utilization
                            </div>
                            <div className="text-2xl font-bold">{metrics.utilizationRate}%</div>
                        </div>
                    </div>
                </div>
            )}

            {/* Table */}
            <div className="bg-card border border-border rounded-xl p-6">
                <Table
                    columns={columns}
                    data={consumers || []}
                    loading={isLoading}
                    emptyMessage={error ? "Failed to load consumers" : "No consumers found"}
                    pagination={true}
                    pageSize={10}
                    pageSizeOptions={[10, 25, 50]}
                    maxHeight="600px"
                    stickyHeader={true}
                    hoverable={true}
                    bordered={false}
                    compact={false}
                    onRowClick={(consumer) => {
                        navigate(`/consumers/${consumer.id}`);
                    }}
                />
            </div>

            {/* Consumer Detail Modal - TODO: Implement later */}
            {selectedConsumer && (
                <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
                    <div className="bg-card border border-border rounded-xl p-6 max-w-2xl w-full mx-4">
                        <h2 className="text-xl font-bold mb-4">Consumer Configuration</h2>
                        <p className="text-muted-foreground">
                            Consumer: {selectedConsumer.name}
                        </p>
                        <div className="mt-6 flex justify-end gap-2">
                            <Button variant="outline" onClick={() => setSelectedConsumer(null)}>
                                Close
                            </Button>
                        </div>
                    </div>
                </div>
            )}
        </div>
    );
}
