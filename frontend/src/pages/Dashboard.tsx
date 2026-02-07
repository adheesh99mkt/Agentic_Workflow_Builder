import { LayoutDashboard, Users, Activity, Zap, Plus, Layers, FileUp, ArrowRight } from 'lucide-react';
import { useNavigate } from 'react-router-dom';

export function Dashboard() {
    const navigate = useNavigate();

    return (
        <div className="p-8 max-w-7xl mx-auto space-y-10">
            <header>
                <h1 className="text-4xl font-extrabold tracking-tight">System Overview</h1>
                <p className="text-muted-foreground mt-2">Monitor your AI labor force and execution metrics.</p>
            </header>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
                {[
                    { label: 'Total Agents', value: '12', icon: Users, color: 'text-blue-500', bg: 'bg-blue-500/10' },
                    { label: 'Active Tasks', value: '3', icon: Activity, color: 'text-green-500', bg: 'bg-green-500/10' },
                    { label: 'Success Rate', value: '98.2%', icon: Zap, color: 'text-amber-500', bg: 'bg-amber-500/10' },
                    { label: 'Total Credits', value: '1.2k', icon: Layers, color: 'text-purple-500', bg: 'bg-purple-500/10' },
                ].map((stat, i) => (
                    <div key={i} className="p-6 bg-card rounded-2xl border border-border flex items-center gap-4 transition-all hover:scale-[1.02]">
                        <div className={`p-3 rounded-xl ${stat.bg} ${stat.color}`}>
                            <stat.icon className="w-6 h-6" />
                        </div>
                        <div>
                            <p className="text-sm font-medium text-muted-foreground">{stat.label}</p>
                            <p className="text-2xl font-bold">{stat.value}</p>
                        </div>
                    </div>
                ))}
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
                <div className="lg:col-span-2 space-y-6">
                    <h2 className="text-2xl font-bold flex items-center gap-2">
                        <Activity className="w-6 h-6 text-primary" />
                        Execution Velocity
                    </h2>
                    <div className="bg-card rounded-2xl border border-border p-8 h-80 flex flex-col items-center justify-center text-muted-foreground border-dashed border-2">
                        <div className="p-4 bg-secondary rounded-full mb-4">
                            <Activity className="w-8 h-8 opacity-20" />
                        </div>
                        <p className="text-sm">Real-time telemetry will appear here once agents begin executing.</p>
                    </div>
                </div>

                <div className="space-y-6">
                    <h2 className="text-2xl font-bold">Quick Actions</h2>
                    <div className="flex flex-col gap-3">
                        <button
                            onClick={() => navigate('/templates')}
                            className="p-4 bg-primary text-primary-foreground rounded-2xl font-semibold flex items-center justify-between group hover:opacity-90 transition-all"
                        >
                            <div className="flex items-center gap-3">
                                <Layers className="w-5 h-5" />
                                <span>Browse Crowd Templates</span>
                            </div>
                            <ArrowRight className="w-5 h-5 group-hover:translate-x-1 transition-transform" />
                        </button>

                        <button
                            onClick={() => navigate('/agents/create')}
                            className="p-4 bg-secondary border border-border rounded-2xl font-semibold flex items-center justify-between group hover:bg-secondary/80 transition-all"
                        >
                            <div className="flex items-center gap-3">
                                <Plus className="w-5 h-5" />
                                <span>Create Custom Agent</span>
                            </div>
                            <ArrowRight className="w-5 h-5 group-hover:translate-x-1 transition-transform text-muted-foreground" />
                        </button>

                        <button
                            className="p-4 bg-secondary border border-border rounded-2xl font-semibold flex items-center justify-between group hover:bg-secondary/80 transition-all"
                        >
                            <div className="flex items-center gap-3">
                                <FileUp className="w-5 h-5" />
                                <span>Update Schema</span>
                            </div>
                            <ArrowRight className="w-5 h-5 group-hover:translate-x-1 transition-transform text-muted-foreground" />
                        </button>
                    </div>
                </div>
            </div>
        </div>
    );
}
