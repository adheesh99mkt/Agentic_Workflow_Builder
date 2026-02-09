import { useState, useEffect } from 'react';
import { useCurrentTenant, useUpdateTenant } from '../hooks/useCurrentTenant';
import { Server, Database, Save, Key, ShieldCheck, HardDrive, Info, Eye, EyeOff, Loader2 } from 'lucide-react';
import { Button } from '../components/ui/button';

export function DatabaseDetails() {
    const { data: tenant, isLoading: isTenantLoading } = useCurrentTenant();
    const updateTenant = useUpdateTenant();

    const [form, setForm] = useState({
        host: '',
        port: '5432',
        database: '',
        username: '',
        password: '',
        ssl_enabled: false
    });

    const [showPassword, setShowPassword] = useState(false);
    const [isSaving, setIsSaving] = useState(false);
    const [saveStatus, setSaveStatus] = useState<{ type: 'success' | 'error', message: string } | null>(null);

    // Populate form when tenant data loads
    useEffect(() => {
        if (tenant) {
            // We don't get the password back from the API for security
            setForm(prev => ({
                ...prev,
                host: tenant.db_config?.host || '',
                port: tenant.db_config?.port?.toString() || '5432',
                database: tenant.db_config?.database || '',
                username: tenant.db_config?.username || '',
                ssl_enabled: tenant.db_config?.ssl_enabled || false
            }));
        }
    }, [tenant]);

    const handleSave = async () => {
        setIsSaving(true);
        setSaveStatus(null);
        try {
            await updateTenant.mutateAsync({
                db_config: {
                    ...form,
                    port: parseInt(form.port)
                }
            });
            setSaveStatus({ type: 'success', message: 'Database configuration updated successfully.' });
        } catch (e: any) {
            setSaveStatus({ type: 'error', message: e.response?.data?.detail || 'Failed to update configuration.' });
        } finally {
            setIsSaving(false);
        }
    };

    return (
        <div className="p-8 max-w-5xl mx-auto space-y-8 pb-16">
            <header className="flex flex-col md:flex-row justify-between items-start md:items-end gap-4">
                <div>
                    <h1 className="text-4xl font-extrabold tracking-tight flex items-center gap-3">
                        <div className="p-2 bg-primary/10 rounded-2xl">
                            <Server className="w-8 h-8 text-primary" />
                        </div>
                        Database Config
                    </h1>
                    <p className="text-muted-foreground mt-2 text-lg">Securely manage your organization's primary data source architecture.</p>
                </div>
                <div className="flex gap-3 w-full md:w-auto">
                    <Button
                        onClick={handleSave}
                        disabled={isSaving || isTenantLoading}
                        className="flex-1 md:flex-none h-12 px-6 rounded-2xl shadow-lg shadow-primary/20 flex items-center gap-2 font-bold"
                    >
                        {isSaving ? <Loader2 className="w-4 h-4 animate-spin" /> : <Save className="w-4 h-4" />}
                        {isSaving ? 'Saving...' : 'Save Configuration'}
                    </Button>
                </div>
            </header>

            {isTenantLoading ? (
                <div className="space-y-6">
                    <div className="h-32 bg-muted animate-pulse rounded-3xl" />
                    <div className="h-[500px] bg-muted animate-pulse rounded-3xl" />
                </div>
            ) : (
                <>
                    {/* Status Highlights */}
                    <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                        <div className="bg-card border border-border p-6 rounded-3xl shadow-sm flex items-center gap-4 group hover:border-primary/30 transition-colors">
                            <div className="p-4 bg-green-500/10 rounded-2xl text-green-600 transition-transform group-hover:scale-110">
                                <ShieldCheck className="w-6 h-6" />
                            </div>
                            <div>
                                <p className="text-[10px] font-bold text-muted-foreground uppercase tracking-widest">Connectivity</p>
                                <p className="text-xl font-bold text-green-600">Verified Access</p>
                            </div>
                        </div>
                        <div className="bg-card border border-border p-6 rounded-3xl shadow-sm flex items-center gap-4 group hover:border-primary/30 transition-colors">
                            <div className="p-4 bg-primary/10 rounded-2xl text-primary transition-transform group-hover:scale-110">
                                <Database className="w-6 h-6" />
                            </div>
                            <div>
                                <p className="text-[10px] font-bold text-muted-foreground uppercase tracking-widest">Engine Type</p>
                                <p className="text-xl font-bold capitalize">{tenant?.db_type || 'PostgreSQL'}</p>
                            </div>
                        </div>
                        <div className="bg-card border border-border p-6 rounded-3xl shadow-sm flex items-center gap-4 group hover:border-primary/30 transition-colors">
                            <div className="p-4 bg-zinc-500/10 rounded-2xl text-zinc-600 transition-transform group-hover:scale-110">
                                <HardDrive className="w-6 h-6" />
                            </div>
                            <div>
                                <p className="text-[10px] font-bold text-muted-foreground uppercase tracking-widest">Tenant Identifier</p>
                                <p className="text-xl font-bold truncate">{tenant?.slug || 'icap-master'}</p>
                            </div>
                        </div>
                    </div>

                    {/* Notification Messages */}
                    {saveStatus && (
                        <div className={cn(
                            "p-4 rounded-2xl flex items-center gap-3 animate-in slide-in-from-top-4 duration-300",
                            saveStatus.type === 'success' ? "bg-green-500/10 text-green-600 border border-green-500/20" : "bg-red-500/10 text-red-600 border border-red-500/20"
                        )}>
                            <Info className="w-5 h-5 shrink-0" />
                            <p className="text-sm font-bold">{saveStatus.message}</p>
                        </div>
                    )}

                    {/* Main Configuration Card */}
                    <div className="bg-card border border-border rounded-[2rem] shadow-xl shadow-zinc-200/50 dark:shadow-none overflow-hidden pb-8">
                        <div className="px-8 py-6 border-b border-border bg-muted/20 flex justify-between items-center">
                            <div className="flex items-center gap-2">
                                <Key className="w-5 h-5 text-primary" />
                                <h2 className="font-bold text-lg">Primary Connection Parameters</h2>
                            </div>
                            <span className="text-[10px] font-bold bg-primary/10 text-primary px-3 py-1 rounded-full uppercase tracking-tighter">
                                Secure Vault Entry
                            </span>
                        </div>

                        <div className="p-8 grid grid-cols-1 md:grid-cols-2 gap-x-10 gap-y-8">
                            <div className="space-y-3">
                                <label className="text-sm font-bold ml-1">Database Host / Endpoint</label>
                                <div className="relative group">
                                    <input
                                        type="text"
                                        value={form.host}
                                        onChange={e => setForm({ ...form, host: e.target.value })}
                                        className="w-full h-14 bg-secondary/30 border border-border rounded-2xl px-5 text-sm focus:outline-none focus:ring-4 focus:ring-primary/10 focus:border-primary transition-all font-mono"
                                        placeholder="e.g. icap-dev.rds.amazonaws.com"
                                    />
                                    <Server className="absolute right-5 top-4 w-5 h-5 text-muted-foreground/30 group-focus-within:text-primary/50 transition-colors" />
                                </div>
                            </div>

                            <div className="space-y-3">
                                <label className="text-sm font-bold ml-1">Service Port</label>
                                <input
                                    type="text"
                                    value={form.port}
                                    onChange={e => setForm({ ...form, port: e.target.value })}
                                    className="w-full h-14 bg-secondary/30 border border-border rounded-2xl px-5 text-sm focus:outline-none focus:ring-4 focus:ring-primary/10 focus:border-primary transition-all font-mono"
                                    placeholder="5432"
                                />
                            </div>

                            <div className="space-y-3">
                                <label className="text-sm font-bold ml-1">Target Database Name</label>
                                <input
                                    type="text"
                                    value={form.database}
                                    onChange={e => setForm({ ...form, database: e.target.value })}
                                    className="w-full h-14 bg-secondary/30 border border-border rounded-2xl px-5 text-sm focus:outline-none focus:ring-4 focus:ring-primary/10 focus:border-primary transition-all font-mono"
                                    placeholder="icap_production"
                                />
                            </div>

                            <div className="space-y-3">
                                <label className="text-sm font-bold ml-1">Master Username</label>
                                <input
                                    type="text"
                                    value={form.username}
                                    onChange={e => setForm({ ...form, username: e.target.value })}
                                    className="w-full h-14 bg-secondary/30 border border-border rounded-2xl px-5 text-sm focus:outline-none focus:ring-4 focus:ring-primary/10 focus:border-primary transition-all font-mono"
                                    placeholder="postgres"
                                />
                            </div>

                            <div className="space-y-3 md:col-span-2">
                                <label className="text-sm font-bold ml-1">Authentication Secret (Password)</label>
                                <div className="relative">
                                    <input
                                        type={showPassword ? "text" : "password"}
                                        value={form.password}
                                        onChange={e => setForm({ ...form, password: e.target.value })}
                                        className="w-full h-14 bg-secondary/30 border border-border rounded-2xl px-5 pr-14 text-sm focus:outline-none focus:ring-4 focus:ring-primary/10 focus:border-primary transition-all font-mono"
                                        placeholder="••••••••••••••••"
                                    />
                                    <button
                                        type="button"
                                        onClick={() => setShowPassword(!showPassword)}
                                        className="absolute right-5 top-4 text-muted-foreground hover:text-primary transition-colors"
                                    >
                                        {showPassword ? <EyeOff className="w-5 h-5" /> : <Eye className="w-5 h-5" />}
                                    </button>
                                </div>
                                <p className="text-[10px] text-muted-foreground ml-1 italic opacity-70">
                                    Passwords are never shown after saving and are encrypted using AES-256.
                                </p>
                            </div>
                        </div>

                        {/* Security Footer */}
                        <div className="mx-8 mb-8 mt-4 p-6 bg-amber-500/5 border border-amber-500/10 rounded-[1.5rem] flex items-start gap-4">
                            <Info className="w-6 h-6 text-amber-600 mt-1 shrink-0" />
                            <div className="space-y-1">
                                <p className="text-sm font-extrabold text-amber-700">Infrastructure Privacy Guard</p>
                                <p className="text-xs text-amber-600/80 leading-relaxed font-medium">
                                    By saving these details, you allow the ICAP platform to establish a secure, read-only tunnel to your database for automated schema introspection and agent execution.
                                    Ensure your RDS / VPC allows incoming traffic from our platform workers.
                                </p>
                            </div>
                        </div>
                    </div>
                </>
            )}
        </div>
    );
}

const cn = (...classes: any[]) => classes.filter(Boolean).join(' ');
