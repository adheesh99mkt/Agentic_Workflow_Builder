import { useWorkspaces } from '../hooks/useWorkspaces';
import { Building2, Plus, Globe, Database, Settings2, ShieldCheck, Activity, Search, ExternalLink } from 'lucide-react';
import { Button } from '../components/ui/button';
import { cn } from '../lib/utils';

export function Workspaces() {
    const { data: workspaces, isLoading, error } = useWorkspaces();

    const getStatusBadge = (status: string) => {
        const isActive = status === 'active';
        return (
            <span className={cn(
                "px-2 py-0.5 rounded text-[10px] font-bold uppercase",
                isActive ? "bg-green-100 text-green-700" : "bg-amber-100 text-amber-700"
            )}>
                {status}
            </span>
        );
    };

    return (
        <div className="p-4 sm:p-6 lg:p-8 max-w-7xl mx-auto space-y-8">
            <header className="flex flex-col sm:flex-row justify-between sm:items-end gap-4">
                <div>
                    <h1 className="text-2xl sm:text-3xl font-bold flex items-center gap-3">
                        <Building2 className="w-8 h-8 text-primary" />
                        Workspace Management
                    </h1>
                    <p className="text-muted-foreground mt-2">Global overview of all provisioned organizations.</p>
                </div>
                <Button className="h-11 flex items-center gap-2">
                    <Plus className="w-4 h-4" />
                    New Workspace
                </Button>
            </header>

            {/* Platform Stats */}
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
                {[
                    { label: 'Total Organizations', value: workspaces?.length || 0, icon: Globe },
                    { label: 'Active Subscriptions', value: workspaces?.filter(t => t.status === 'active').length || 0, icon: ShieldCheck },
                    { label: 'Schema Deployments', value: workspaces?.filter(t => t.schema_version > 0).length || 0, icon: Database },
                    { label: 'System Health', value: '99.9%', icon: Activity },
                ].map((s, i) => (
                    <div key={i} className="bg-card border border-border p-4 rounded-xl flex items-center gap-4">
                        <div className="p-2 bg-primary/10 rounded-lg">
                            <s.icon className="w-5 h-5 text-primary" />
                        </div>
                        <div>
                            <div className="text-xs text-muted-foreground font-medium uppercase">{s.label}</div>
                            <div className="text-xl font-bold">{s.value}</div>
                        </div>
                    </div>
                ))}
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                {isLoading ? (
                    Array.from({ length: 3 }).map((_, i) => (
                        <div key={i} className="bg-card border border-border rounded-2xl h-48 animate-pulse" />
                    ))
                ) : error ? (
                    <div className="col-span-full py-20 text-center text-muted-foreground bg-card border border-border border-dashed rounded-2xl">
                        <Search className="w-12 h-12 mx-auto mb-4 opacity-10" />
                        <p>Access denied or platform service unavailable.</p>
                        <p className="text-xs mt-1">Ensure you have 'platform_admin' permissions.</p>
                    </div>
                ) : (
                    workspaces?.map((workspace) => (
                        <div key={workspace.id} className="group bg-card border border-border rounded-2xl p-6 hover:shadow-md transition-all relative overflow-hidden">
                            <div className="absolute top-0 right-0 p-4 opacity-100 md:opacity-0 md:group-hover:opacity-100 transition-opacity">
                                <Button variant="ghost" size="icon" className="h-11 w-11">
                                    <Settings2 className="w-4 h-4" />
                                </Button>
                            </div>

                            <div className="flex items-start gap-4 mb-4">
                                <div className="w-12 h-12 rounded-xl bg-gradient-to-br from-zinc-100 to-zinc-200 dark:from-zinc-800 dark:to-zinc-900 flex items-center justify-center font-bold text-lg text-zinc-500">
                                    {workspace.name[0]}
                                </div>
                                <div className="flex-1 min-w-0">
                                    <h3 className="font-bold truncate text-lg">{workspace.name}</h3>
                                    <div className="flex items-center gap-2 mt-1">
                                        <span className="text-xs text-muted-foreground font-mono truncate">/{workspace.slug}</span>
                                        {getStatusBadge(workspace.status)}
                                    </div>
                                </div>
                            </div>

                            <div className="space-y-3 py-4 border-y border-border/50">
                                <div className="flex justify-between text-sm">
                                    <span className="text-muted-foreground flex items-center gap-2">
                                        <Database className="w-3.5 h-3.5" /> Database
                                    </span>
                                    <span className="font-medium capitalize">{workspace.db_type}</span>
                                </div>
                                <div className="flex justify-between text-sm">
                                    <span className="text-muted-foreground flex items-center gap-2">
                                        <ShieldCheck className="w-3.5 h-3.5" /> Schema Ver.
                                    </span>
                                    <span className="font-medium">v{workspace.schema_version}</span>
                                </div>
                            </div>

                            <div className="mt-6 flex gap-2">
                                <Button className="flex-1 text-xs h-11 bg-zinc-900 hover:bg-zinc-800 dark:bg-white dark:text-black dark:hover:bg-zinc-200">
                                    Enter Workstation
                                </Button>
                                <Button variant="outline" size="icon" className="h-11 w-11">
                                    <ExternalLink className="w-4 h-4" />
                                </Button>
                            </div>
                        </div>
                    ))
                )}
            </div>
        </div>
    );
}
