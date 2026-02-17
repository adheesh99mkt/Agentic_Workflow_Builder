import { Activity, Users, Zap, Layers } from 'lucide-react';
import { useAgents } from '../hooks/useAgents';

export function Dashboard() {
    const { data: agents } = useAgents();

    const stats = [
        { label: 'Total Agents', value: agents?.length || '0', icon: Users, color: 'text-blue-500', bg: 'bg-blue-500/10' },
        { label: 'Active Tasks', value: '3', icon: Activity, color: 'text-green-500', bg: 'bg-green-500/10' },
        { label: 'Success Rate', value: '98.2%', icon: Zap, color: 'text-amber-500', bg: 'bg-amber-500/10' },
        { label: 'Total Credits', value: '1.2k', icon: Layers, color: 'text-purple-500', bg: 'bg-purple-500/10' },
    ];

    return (
        <div className="p-4 sm:p-6 lg:p-8 max-w-7xl mx-auto space-y-8 sm:space-y-10">
            <header>
                <h1 className="text-3xl sm:text-4xl font-extrabold tracking-tight">System Overview</h1>
                <p className="text-muted-foreground mt-2">Monitor your AI labor force and execution metrics.</p>
            </header>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
                {stats.map((stat, i) => (
                    <div key={i} className="p-5 sm:p-6 bg-card rounded-2xl border border-border flex items-center gap-4 transition-all hover:scale-[1.02]">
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

            <div className="mt-8">
                <div className="space-y-6">
                    <h2 className="text-xl sm:text-2xl font-bold flex items-center gap-2">
                        <Activity className="w-6 h-6 text-primary" />
                        Execution Velocity
                    </h2>
                    <div className="bg-card rounded-2xl border-border p-5 sm:p-8 h-72 sm:h-80 flex flex-col items-center justify-center text-muted-foreground border-dashed border-2">
                        <div className="p-4 bg-secondary rounded-full mb-4">
                            <Activity className="w-8 h-8 opacity-20" />
                        </div>
                        <p className="text-sm">Real-time telemetry will appear here once agents begin executing.</p>
                    </div>
                </div>
            </div>
        </div>
    );
}
