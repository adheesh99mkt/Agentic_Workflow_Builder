import { useState } from 'react';
import { useRoles, useCreateRole, useUpdateRole, useDeleteRole } from '../hooks/useRoles';
import { Shield, Plus, X, Check, Trash2, Edit2, LayoutDashboard, Bot, Library, Activity, Database, Server, Key, Users, Save } from 'lucide-react';
import { Button } from '../components/ui/button';
import { cn } from '../lib/utils';

interface PermissionEntry {
    id: string;
    label: string;
    icon: any;
    description: string;
}

const PERMISSIONS: PermissionEntry[] = [
    { id: 'dashboard', label: 'Dashboard', icon: LayoutDashboard, description: 'Access to system overview and metrics' },
    { id: 'agents', label: 'Agents', icon: Bot, description: 'Create and manage AI agents' },
    { id: 'library', label: 'Blueprints', icon: Library, description: 'Access to pre-built templates' },
    { id: 'executions', label: 'Executions', icon: Activity, description: 'Monitor agent task logs' },
    { id: 'schema', label: 'Data Schema', icon: Database, description: 'Manage CSV schema mappings' },
    { id: 'database', label: 'Database Details', icon: Server, description: 'Configure organization data sources' },
    { id: 'api-keys', label: 'API Keys', icon: Key, description: 'Manage developer integration keys' },
    { id: 'users', label: 'User Management', icon: Users, description: 'Manage organization members' },
    { id: 'roles', label: 'Roles & Permissions', icon: Shield, description: 'Configure granular access levels' },
];

export function Roles() {
    const { data: roles, isLoading } = useRoles();
    const createRole = useCreateRole();
    const updateRole = useUpdateRole();
    const deleteRole = useDeleteRole();

    const [isModalOpen, setIsModalOpen] = useState(false);
    const [editingRole, setEditingRole] = useState<any>(null);
    const [name, setName] = useState('');
    const [description, setDescription] = useState('');
    const [selectedPermissions, setSelectedPermissions] = useState<string[]>([]);

    const handleOpenModal = (role?: any) => {
        if (role) {
            setEditingRole(role);
            setName(role.name);
            setDescription(role.description || '');
            setSelectedPermissions(role.permissions || []);
        } else {
            setEditingRole(null);
            setName('');
            setDescription('');
            setSelectedPermissions(['dashboard']); // Default
        }
        setIsModalOpen(true);
    };

    const handleSave = async (e: React.FormEvent) => {
        e.preventDefault();
        const payload = { name, description, permissions: selectedPermissions };

        if (editingRole) {
            await updateRole.mutateAsync({ id: editingRole.id, data: payload });
        } else {
            await createRole.mutateAsync(payload);
        }
        setIsModalOpen(false);
    };

    const togglePermission = (id: string) => {
        setSelectedPermissions(prev =>
            prev.includes(id) ? prev.filter(p => p !== id) : [...prev, id]
        );
    };

    return (
        <div className="p-8 max-w-7xl mx-auto space-y-8">
            <header className="flex justify-between items-end">
                <div>
                    <h1 className="text-3xl font-bold flex items-center gap-3">
                        <Shield className="w-8 h-8 text-primary" />
                        Roles & Permissions
                    </h1>
                    <p className="text-muted-foreground mt-2">Define granular access control for your organization.</p>
                </div>
                <Button onClick={() => handleOpenModal()} className="flex items-center gap-2">
                    <Plus className="w-4 h-4" />
                    Create New Role
                </Button>
            </header>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                {isLoading ? (
                    Array.from({ length: 3 }).map((_, i) => (
                        <div key={i} className=" bg-card border border-border h-48 rounded-2xl animate-pulse" />
                    ))
                ) : roles?.length === 0 ? (
                    <div className="col-span-full py-16 text-center bg-card border border-border border-dashed rounded-2xl">
                        <Shield className="w-12 h-12 mx-auto text-muted-foreground opacity-20 mb-4" />
                        <h3 className="text-lg font-bold">No Custom Roles Yet</h3>
                        <p className="text-sm text-muted-foreground mt-1 max-w-sm mx-auto mb-6">
                            Custom roles allow you to define specific access levels for your team members.
                        </p>
                        <Button variant="outline" onClick={() => handleOpenModal()}>
                            Create First Role
                        </Button>
                    </div>
                ) : (
                    roles?.map((role) => (
                        // ... existing role card ...
                        <div key={role.id} className="bg-card border border-border rounded-2xl p-6 flex flex-col justify-between hover:shadow-md transition-all">
                            <div>
                                <div className="flex justify-between items-start mb-4">
                                    <div className="p-2 bg-primary/10 rounded-lg">
                                        <Shield className="w-5 h-5 text-primary" />
                                    </div>
                                    <div className="flex gap-1">
                                        <Button variant="ghost" size="icon" onClick={() => handleOpenModal(role)} className="h-8 w-8 text-muted-foreground hover:text-primary">
                                            <Edit2 className="w-4 h-4" />
                                        </Button>
                                        <Button variant="ghost" size="icon" onClick={() => deleteRole.mutate(role.id)} className="h-8 w-8 text-muted-foreground hover:text-red-500">
                                            <Trash2 className="w-4 h-4" />
                                        </Button>
                                    </div>
                                </div>
                                <h3 className="text-xl font-bold">{role.name}</h3>
                                <p className="text-sm text-muted-foreground mt-1 mb-4">{role.description || 'No description provided.'}</p>

                                <div className="flex flex-wrap gap-1.5">
                                    {role.permissions.map(p => (
                                        <span key={p} className="text-[10px] font-bold uppercase py-0.5 px-1.5 bg-secondary border border-border rounded text-muted-foreground">
                                            {p}
                                        </span>
                                    ))}
                                </div>
                            </div>
                        </div>
                    ))
                )}
            </div>

            {/* Role Editor Modal */}
            {isModalOpen && (
                <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 backdrop-blur-sm p-4 text-foreground">
                    <div className="bg-card w-full max-w-4xl max-h-[90vh] border border-border rounded-2xl shadow-2xl overflow-hidden flex flex-col animate-in fade-in zoom-in duration-200">
                        <div className="p-6 border-b border-border flex justify-between items-center bg-muted/20">
                            <div>
                                <h2 className="text-2xl font-bold">{editingRole ? 'Edit Role' : 'Create New Role'}</h2>
                                <p className="text-sm text-muted-foreground">Select the routes and features this role can access.</p>
                            </div>
                            <button onClick={() => setIsModalOpen(false)} className="p-2 hover:bg-muted rounded-full">
                                <X className="w-5 h-5" />
                            </button>
                        </div>

                        <form onSubmit={handleSave} className="flex-1 overflow-y-auto p-8 space-y-8">
                            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                                <div className="space-y-2">
                                    <label className="text-sm font-semibold">Role Name</label>
                                    <input
                                        required
                                        value={name}
                                        onChange={e => setName(e.target.value)}
                                        className="w-full bg-secondary/50 border border-border rounded-xl px-4 py-2.5 focus:outline-none focus:ring-2 focus:ring-primary/20"
                                        placeholder="e.g. Finance Analyst"
                                    />
                                </div>
                                <div className="space-y-2">
                                    <label className="text-sm font-semibold">Description</label>
                                    <input
                                        value={description}
                                        onChange={e => setDescription(e.target.value)}
                                        className="w-full bg-secondary/50 border border-border rounded-xl px-4 py-2.5 focus:outline-none focus:ring-2 focus:ring-primary/20"
                                        placeholder="Brief purpose of this role"
                                    />
                                </div>
                            </div>

                            <div className="space-y-4">
                                <h3 className="text-lg font-bold flex items-center gap-2">
                                    <Edit2 className="w-4 h-4 text-primary" />
                                    Access Matrix
                                </h3>
                                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                                    {PERMISSIONS.map(p => {
                                        const isSelected = selectedPermissions.includes(p.id);
                                        return (
                                            <div
                                                key={p.id}
                                                onClick={() => togglePermission(p.id)}
                                                className={cn(
                                                    "group p-4 border rounded-xl cursor-pointer transition-all flex items-start gap-4 hover:border-primary/50",
                                                    isSelected ? "bg-primary/5 border-primary shadow-sm ring-1 ring-primary/20" : "bg-card border-border border-dashed"
                                                )}
                                            >
                                                <div className={cn(
                                                    "p-2 rounded-lg transition-colors",
                                                    isSelected ? "bg-primary text-white" : "bg-muted text-muted-foreground group-hover:bg-muted/80"
                                                )}>
                                                    <p.icon className="w-4 h-4" />
                                                </div>
                                                <div className="flex-1">
                                                    <div className="flex items-center justify-between">
                                                        <span className="text-sm font-bold">{p.label}</span>
                                                        {isSelected && <Check className="w-4 h-4 text-primary" />}
                                                    </div>
                                                    <p className="text-[11px] text-muted-foreground leading-tight mt-1">{p.description}</p>
                                                </div>
                                            </div>
                                        );
                                    })}
                                </div>
                            </div>
                        </form>

                        <div className="p-6 border-t border-border bg-muted/20 flex justify-end gap-3">
                            <Button variant="outline" onClick={() => setIsModalOpen(false)}>Cancel</Button>
                            <Button onClick={handleSave} className="flex items-center gap-2 px-8">
                                <Save className="w-4 h-4" />
                                {editingRole ? 'Update Role' : 'Activate Role'}
                            </Button>
                        </div>
                    </div>
                </div>
            )}
        </div>
    );
}
