/* eslint-disable @typescript-eslint/no-unused-vars */
/* eslint-disable @typescript-eslint/no-explicit-any */
import { useState, useMemo } from 'react';
import { useWorkspaceRoles, useCreateCustomRole, useUpdateRole, useDeleteRole, usePermissions, useMasterRoles } from '../hooks/useRoles';
import { Shield, Plus, X, Check, Trash2, Edit2, LayoutDashboard, Bot, Library, Activity, Database, Server, Key, Users, Save, Lock } from 'lucide-react';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Select } from '../components/ui/select';
import { cn } from '../lib/utils';
import { H2, H3, P, Small } from '../components/ui/typography';

// Icon mapping for dynamic permissions
const getPermissionIcon = (name: string) => {
    const iconMap: Record<string, React.ComponentType<any>> = {
        'Dashboard': LayoutDashboard,
        'Agents': Bot,
        'Templates': Library,
        'Library': Library,
        'Executions': Activity,
        'Schema': Database,
        'Database': Server,
        'API Keys': Key,
        'Consumers': Users,
        'Workspaces': Users,
        'Users': Users,
        'Roles': Shield,
    };
    return iconMap[name] || Shield; // Default to Shield icon
};

export function Roles() {
    const { data: workspaceRoles, isLoading } = useWorkspaceRoles();
    const { data: permissions, isLoading: permissionsLoading } = usePermissions();
    const { data: masterRoles } = useMasterRoles();
    const createCustomRole = useCreateCustomRole();
    const updateRole = useUpdateRole();
    const deleteRole = useDeleteRole();

    // Separate system and custom roles
    const systemRoles = workspaceRoles?.filter(r => r.is_system_role) || [];
    const customRoles = workspaceRoles?.filter(r => !r.is_system_role) || [];

    // Get workspace-level base roles (workspace_admin and workspace_user) for custom role creation
    const baseRoleOptions = useMemo(() => {
        if (!masterRoles) return [];
        return masterRoles.filter(r =>
            r.name === 'workspace_admin' || r.name === 'workspace_user'
        );
    }, [masterRoles]);

    const [isModalOpen, setIsModalOpen] = useState(false);
    const [editingRole, setEditingRole] = useState<any>(null);
    const [name, setName] = useState('');
    const [description, setDescription] = useState('');
    const [selectedBaseRoleId, setSelectedBaseRoleId] = useState<string>('');
    const [selectedPermissionIds, setSelectedPermissionIds] = useState<string[]>([]);

    const handleOpenModal = (role?: any) => {
        if (role) {
            // EDITING MODE (Legacy endpoint for now)
            setEditingRole(role);
            setName(role.name);
            setDescription(role.description || '');
            // For editing, we still use permission names (legacy)
            setSelectedPermissionIds(role.permissions || []);
        } else {
            // CREATE MODE (UUID-based)
            setEditingRole(null);
            setName('');
            setDescription('');
            // Default to workspace_user base role
            const defaultBaseRole = baseRoleOptions.find(r => r.name === 'workspace_user');
            setSelectedBaseRoleId(defaultBaseRole?.id || '');
            setSelectedPermissionIds([]);
        }
        setIsModalOpen(true);
    };

    const handleSave = async (e: React.FormEvent) => {
        e.preventDefault();

        if (editingRole) {
            // LEGACY UPDATE (string-based permissions)
            const payload = { name, description, permissions: selectedPermissionIds };
            await updateRole.mutateAsync({ id: editingRole.id, data: payload });
        } else {
            // NEW CREATE (UUID-based)
            if (!selectedBaseRoleId) {
                alert('Please select a base role');
                return;
            }
            const payload = {
                name,
                description,
                base_role_id: selectedBaseRoleId,
                permission_ids: selectedPermissionIds
            };
            await createCustomRole.mutateAsync(payload);
        }
        setIsModalOpen(false);
    };

    const togglePermission = (id: string) => {
        setSelectedPermissionIds(prev =>
            prev.includes(id) ? prev.filter(p => p !== id) : [...prev, id]
        );
    };

    return (
        <div className="p-4 sm:p-6 lg:p-8 max-w-7xl mx-auto space-y-8">
            <header className="flex flex-col sm:flex-row justify-between sm:items-end gap-4">
                <div>
                    <h1 className="text-2xl sm:text-3xl font-bold flex items-center gap-3">
                        <Shield className="w-8 h-8 text-primary" />
                        Roles & Permissions
                    </h1>
                    <p className="text-muted-foreground mt-2">Define granular access control for your organization.</p>
                </div>
                <Button onClick={() => handleOpenModal()} className="h-11 flex items-center gap-2">
                    <Plus className="w-4 h-4" />
                    Create New Role
                </Button>
            </header>

            {/* System Roles Section */}
            {systemRoles.length > 0 && (
                <div className="space-y-4">
                    <div className="flex items-center gap-2">
                        <Lock className="w-5 h-5 text-muted-foreground" />
                        <h2 className="text-xl font-bold">System Roles</h2>
                        <span className="text-xs text-muted-foreground">(Read-only)</span>
                    </div>
                    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                        {systemRoles.map((role) => (
                            <div key={role.id} className="bg-muted/30 border border-border rounded-2xl p-6 flex flex-col justify-between">
                                <div>
                                    <div className="flex justify-between items-start mb-4">
                                        <div className="p-2 bg-muted rounded-lg">
                                            <Shield className="w-5 h-5 text-muted-foreground" />
                                        </div>
                                        <div className="px-2 py-1 bg-secondary rounded-md">
                                            <Lock className="w-3 h-3 text-muted-foreground" />
                                        </div>
                                    </div>
                                    <h3 className="text-xl font-bold">{role.name}</h3>
                                    <p className="text-sm text-muted-foreground mt-1">
                                        {role.description || `System-defined ${role.master_role_name || role.name} role`}
                                    </p>
                                </div>
                            </div>
                        ))}
                    </div>
                </div>
            )}

            {/* Custom Roles Section */}
            <div className="space-y-4">
                <div className="flex items-center gap-2">
                    <Shield className="w-5 h-5 text-primary" />
                    <H2>Custom Roles</H2>
                </div>
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                    {isLoading ? (
                        Array.from({ length: 3 }).map((_, i) => (
                            <div key={i} className="bg-card border border-border h-48 rounded-2xl animate-pulse" />
                        ))
                    ) : customRoles.length === 0 ? (
                        <div className="col-span-full py-16 text-center bg-card border border-border border-dashed rounded-2xl">
                            <Shield className="w-12 h-12 mx-auto text-muted-foreground opacity-20 mb-4" />
                            <H3>No Custom Roles Yet</H3>
                            <P className="text-muted-foreground mt-1 max-w-sm mx-auto mb-6">
                                Custom roles allow you to define specific access levels for your team members.
                            </P>
                            <Button variant="outline" onClick={() => handleOpenModal()}>
                                Create First Role
                            </Button>
                        </div>
                    ) : (
                        customRoles.map((role) => (
                            <div key={role.id} className="bg-card border border-border rounded-2xl p-6 flex flex-col justify-between hover:shadow-md transition-all">
                                <div>
                                    <div className="flex justify-between items-start mb-4">
                                        <div className="p-2 bg-primary/10 rounded-lg">
                                            <Shield className="w-5 h-5 text-primary" />
                                        </div>
                                        <div className="flex gap-1">
                                            <Button variant="ghost" size="icon" onClick={() => handleOpenModal(role)} className="h-11 w-11 text-muted-foreground hover:text-primary">
                                                <Edit2 className="w-4 h-4" />
                                            </Button>
                                            <Button variant="ghost" size="icon" onClick={() => deleteRole.mutate(role.id)} className="h-11 w-11 text-muted-foreground hover:text-red-500">
                                                <Trash2 className="w-4 h-4" />
                                            </Button>
                                        </div>
                                    </div>
                                    <H3>{role.name}</H3>
                                    <P className="text-muted-foreground mt-1 mb-2">{role.description || 'No description provided.'}</P>
                                    <Small className="text-muted-foreground">
                                        Based on: <span className="font-semibold">{role.master_role_name}</span>
                                    </Small>
                                </div>
                            </div>
                        ))
                    )}
                </div>
            </div>

            {/* Role Editor Modal */}
            {isModalOpen && (
                <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 backdrop-blur-sm p-4 text-foreground">
                    <div className="bg-card w-full max-w-4xl max-h-[90vh] border border-border rounded-2xl shadow-2xl overflow-hidden flex flex-col animate-in fade-in zoom-in duration-200">
                        <div className="p-4 sm:p-6 border-b border-border flex justify-between items-center gap-3 bg-muted/20">
                            <div>
                                <h2 className="text-xl sm:text-2xl font-bold">{editingRole ? 'Edit Role' : 'Create New Role'}</h2>
                                <p className="text-sm text-muted-foreground">Select the routes and features this role can access.</p>
                            </div>
                            <Button onClick={() => setIsModalOpen(false)} variant="ghost" size="icon" className="h-11 w-11 inline-flex items-center justify-center hover:bg-muted rounded-full">
                                <X className="w-5 h-5" />
                            </Button>
                        </div>

                        <form onSubmit={handleSave} className="custom-scroll flex-1 overflow-y-auto p-4 sm:p-8 space-y-8">
                            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                                <div className="space-y-2">
                                    <label className="text-sm font-semibold">Role Name</label>
                                    <Input
                                        required
                                        value={name}
                                        onChange={e => setName(e.target.value)}
                                        placeholder="e.g. Finance Analyst"
                                    />
                                </div>
                                <div className="space-y-2">
                                    <label className="text-sm font-semibold">Description</label>
                                    <Input
                                        value={description}
                                        onChange={e => setDescription(e.target.value)}
                                        placeholder="Brief purpose of this role"
                                    />
                                </div>
                            </div>

                            {/* Base Role Selection (only for new roles) */}
                            {!editingRole && (
                                <div className="space-y-2">
                                    <label className="text-sm font-semibold">Base Role</label>
                                    <Select
                                        required
                                        value={selectedBaseRoleId}
                                        onChange={(value) => setSelectedBaseRoleId(value)}
                                        options={[{ value: '', label: 'Select a base role' }, ...baseRoleOptions.map(role => ({
                                            value: role.id,
                                            label: `${role.display_name} - ${role.description}`
                                        }))]}
                                    />
                                    <p className="text-xs text-muted-foreground">
                                        Custom role will inherit base role permissions plus the ones you select below
                                    </p>
                                </div>
                            )}

                            <div className="space-y-4">
                                <h3 className="text-lg font-bold flex items-center gap-2">
                                    <Edit2 className="w-4 h-4 text-primary" />
                                    Additional Permissions
                                </h3>
                                {permissionsLoading ? (
                                    <div className="text-center py-8 text-muted-foreground">Loading permissions...</div>
                                ) : (
                                    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                                        {permissions?.map(p => {
                                            const isSelected = selectedPermissionIds.includes(p.id);
                                            const Icon = getPermissionIcon(p.name);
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
                                                        <Icon className="w-4 h-4" />
                                                    </div>
                                                    <div className="flex-1">
                                                        <div className="flex items-center justify-between">
                                                            <span className="text-sm font-bold">{p.display_name}</span>
                                                            {isSelected && <Check className="w-4 h-4 text-primary" />}
                                                        </div>
                                                        <p className="text-[11px] text-muted-foreground leading-tight mt-1">{p.description}</p>
                                                    </div>
                                                </div>
                                            );
                                        })}
                                    </div>
                                )}
                            </div>
                        </form>

                        <div className="p-4 sm:p-6 border-t border-border bg-muted/20 flex flex-col sm:flex-row sm:justify-end gap-3">
                            <Button variant="outline" onClick={() => setIsModalOpen(false)} className="w-full sm:w-auto">Cancel</Button>
                            <Button onClick={handleSave} className="w-full sm:w-auto flex items-center justify-center gap-2 px-8">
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
