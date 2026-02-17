import { useState } from 'react';
import { useUsers, useInviteUser, useUpdateUser, useResendInvitation } from '../hooks/useUsers';
import { Users as UsersIcon, UserPlus, CheckCircle2, Search, X, AlertCircle, Edit2, RotateCw, RefreshCw } from 'lucide-react';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Select } from '../components/ui/select';
import { cn } from '../lib/utils';
import { User } from '../services/administration/userService';
import { useWorkspaceRoles } from '../hooks/useRoles';
// import { Shield } from 'lucide-react';

export function Users() {
    // Filter to show only workspace_user role users (regular members)
    const { data: users, isLoading } = useUsers('workspace_user');
    const { data: workspaceRoles } = useWorkspaceRoles();
    const workspaceUserRoles = workspaceRoles?.filter(r => r.master_role_name === 'workspace_user');
    const inviteUser = useInviteUser();
    const updateUser = useUpdateUser();
    const resendInvite = useResendInvitation();
    const [isInviteOpen, setIsInviteOpen] = useState(false);
    const [isEditOpen, setIsEditOpen] = useState(false);
    const [editingUser, setEditingUser] = useState<User | null>(null);

    const [email, setEmail] = useState('');
    const [workspaceRoleId, setWorkspaceRoleId] = useState<string>('');
    const [inviteError, setInviteError] = useState('');
    const [isInviting, setIsInviting] = useState(false);
    const [isResending, setIsResending] = useState<string | null>(null);

    const handleInvite = async (e: React.FormEvent) => {
        e.preventDefault();
        setInviteError('');
        setIsInviting(true);

        try {
            // Backend will handle role validation and assignment
            await inviteUser.mutateAsync({
                email,
                workspace_role_id: workspaceRoleId
            });
            setIsInviteOpen(false);
            setEmail('');
            setWorkspaceRoleId('');
        // eslint-disable-next-line @typescript-eslint/no-explicit-any
        } catch (err: any) {
            setInviteError(err.response?.data?.detail || 'Failed to invite user.');
        } finally {
            setIsInviting(false);
        }
    };

    const handleUpdate = async (e: React.FormEvent) => {
        e.preventDefault();
        if (!editingUser) return;
        try {
            // Backend will handle role validation and assignment
            await updateUser.mutateAsync({
                userId: editingUser.id,
                workspace_role_id: workspaceRoleId
            });
            setIsEditOpen(false);
            setEditingUser(null);
            setWorkspaceRoleId('');
        } catch (err) {
            console.error('Update error:', err);
        }
    };

    const handleResendInvite = async (userId: string) => {
        setIsResending(userId);
        try {
            await resendInvite.mutateAsync(userId);
            // Optionally show a toast
        } catch (err) {
            console.error('Resend error:', err);
        } finally {
            setIsResending(null);
        }
    };

    const openEditModal = (user: User) => {
        setEditingUser(user);
        setWorkspaceRoleId(user.workspace_role_id || '');
        setIsEditOpen(true);
    };

    const getRoleBadge = (user: User) => {
        if (user.role === 'platform_admin') {
            return (
                <span className="px-2 py-1 rounded-full text-[10px] font-bold uppercase tracking-wider bg-purple-100 text-purple-700 border border-purple-200">
                    Super Admin
                </span>
            );
        }

        // Show custom role name if it's a custom role, otherwise show system role name
        const displayName = user.workspace_role?.custom_role_name ||
                           user.workspace_role?.master_role_name ||
                           (user.role === 'workspace_admin' ? 'Admin' : 'User');
        const isAdmin = user.role === 'workspace_admin' || user.role === 'consumer_admin';

        return (
            <span className={cn(
                "px-2 py-1 rounded-full text-[10px] font-bold uppercase tracking-wider",
                isAdmin ? "bg-blue-100 text-blue-700 border border-blue-200" :
                    "bg-zinc-100 text-zinc-600 border border-zinc-200"
            )}>
                {displayName}
            </span>
        );
    };

    return (
        <div className="p-4 sm:p-6 lg:p-8 max-w-7xl mx-auto space-y-8 relative">
            <header className="flex flex-col sm:flex-row justify-between sm:items-end gap-4">
                <div>
                    <h1 className="text-2xl sm:text-3xl font-bold flex items-center gap-3">
                        <UsersIcon className="w-8 h-8 text-primary" />
                        User Management
                    </h1>
                    <p className="text-muted-foreground mt-2">Manage access and roles for your current workspace.</p>
                </div>
                <Button
                    onClick={() => setIsInviteOpen(true)}
                    className="h-11 flex items-center gap-2"
                >
                    <UserPlus className="w-4 h-4" />
                    Invite Member
                </Button>
            </header>

            {/* Invite Modal */}
            {isInviteOpen && (
                <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 backdrop-blur-sm p-4">
                    <div className="custom-scroll bg-card w-full max-w-md max-h-[90vh] overflow-y-auto border border-border rounded-2xl shadow-2xl p-6">
                        <div className="flex justify-between items-center mb-6">
                            <h3 className="text-xl font-bold flex items-center gap-2">
                                <UserPlus className="w-5 h-5 text-primary" />
                                Invite New Member
                            </h3>
                            <Button onClick={() => setIsInviteOpen(false)} variant="ghost" size="icon" className="h-11 w-11 inline-flex items-center justify-center hover:bg-muted rounded-full">
                                <X className="w-4 h-4" />
                            </Button>
                        </div>
                        <form onSubmit={handleInvite} className="space-y-4">
                            <div className="space-y-2">
                                <label className="text-sm font-medium">Email Address</label>
                                <Input
                                    type="email" required value={email} onChange={(e) => setEmail(e.target.value)}
                                    placeholder="coworker@company.com"
                                />
                            </div>
                            <div className="space-y-2">
                                <label className="text-sm font-medium">Select Workspace Role</label>
                                <Select
                                    required
                                    value={workspaceRoleId} onChange={(value) => setWorkspaceRoleId(value)}
                                    options={workspaceUserRoles?.map(r => ({
                                        value: r?.id || '',
                                        label: r?.name || ''
                                    })) || []}
                                    placeholder="Choose a role..."
                                />
                                <p className="text-[10px] text-muted-foreground italic">Roles define exactly what this user can see and do.</p>
                            </div>
                            <Button type="submit" disabled={isInviting} className="w-full h-11 text-sm font-bold mt-2">
                                {isInviting ? "Sending Invite..." : "Send Invite"}
                            </Button>
                            {inviteError && (
                                <div className="p-3 bg-red-50 text-red-600 text-xs rounded-xl flex items-center gap-2">
                                    <AlertCircle className="w-4 h-4 flex-shrink-0" />
                                    {inviteError}
                                </div>
                            )}
                        </form>
                    </div>
                </div>
            )}

            {/* Edit Modal */}
            {isEditOpen && editingUser && (
                <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 backdrop-blur-sm p-4">
                    <div className="custom-scroll bg-card w-full max-w-md max-h-[90vh] overflow-y-auto border border-border rounded-2xl shadow-2xl p-6">
                        <div className="flex justify-between items-center mb-6">
                            <h3 className="text-xl font-bold flex items-center gap-2">
                                <Edit2 className="w-5 h-5 text-primary" />
                                Edit Member
                            </h3>
                            <Button onClick={() => setIsEditOpen(false)} variant="ghost" size="icon" className="h-11 w-11 inline-flex items-center justify-center hover:bg-muted rounded-full">
                                <X className="w-4 h-4" />
                            </Button>
                        </div>
                        <form onSubmit={handleUpdate} className="space-y-4">
                            <div className="space-y-1">
                                <label className="text-sm font-medium">Email</label>
                                <Input
                                    value={editingUser.email}
                                    readOnly
                                    className="text-sm text-muted-foreground bg-muted"
                                />
                            </div>
                            <div className="space-y-2">
                                <label className="text-sm font-medium">Workspace Role</label>
                                <Select
                                    value={workspaceRoleId}
                                    onChange={(value) => setWorkspaceRoleId(value)}
                                    options={[{ value: '', label: 'Default (Based on Account Type)' }, ...workspaceUserRoles?.map(r => ({
                                        value: r?.id || '',
                                        label: r?.name || ''
                                    })) || []]}
                                />
                            </div>
                            <Button type="submit" disabled={updateUser.isPending} className="w-full h-11 text-sm font-bold mt-4">
                                {updateUser.isPending ? "Updating..." : "Save Changes"}
                            </Button>
                        </form>
                    </div>
                </div>
            )}

            {/* Search & Stats */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                <div className="md:col-span-2">
                    <Input
                        placeholder="Search users..."
                        iconLeft={<Search className="h-4 w-4" />}
                    />
                </div>
                <div className="flex flex-wrap gap-3 md:justify-end">
                    <div className="px-4 py-2 bg-card border border-border rounded-xl text-center min-w-[96px] sm:min-w-[100px]">
                        <div className="text-xs text-muted-foreground uppercase font-semibold">Total</div>
                        <div className="text-xl font-bold">{users?.length || 0}</div>
                    </div>
                    <div className="px-4 py-2 bg-card border border-border rounded-xl text-center min-w-[96px] sm:min-w-[100px]">
                        <div className="text-xs text-muted-foreground uppercase font-semibold">Verified</div>
                        <div className="text-xl font-bold text-green-600">{users?.filter(u => u.email_verified).length || 0}</div>
                    </div>
                </div>
            </div>

            <div className="custom-scroll bg-card border border-border rounded-2xl overflow-x-auto shadow-sm">
                <table className="w-full min-w-[760px] text-left border-collapse">
                    <thead>
                        <tr className="bg-muted/30 border-b border-border">
                            <th className="px-4 sm:px-6 py-4 text-sm font-semibold text-muted-foreground whitespace-nowrap">User</th>
                            <th className="px-4 sm:px-6 py-4 text-sm font-semibold text-muted-foreground whitespace-nowrap">Role</th>
                            <th className="px-4 sm:px-6 py-4 text-sm font-semibold text-muted-foreground whitespace-nowrap">Status</th>
                            <th className="px-4 sm:px-6 py-4 text-sm font-semibold text-muted-foreground text-right whitespace-nowrap">Actions</th>
                        </tr>
                    </thead>
                    <tbody className="divide-y divide-border">
                        {isLoading ? (
                            Array.from({ length: 3 }).map((_, i) => (
                                <tr key={i} className="animate-pulse">
                                    <td className="px-4 sm:px-6 py-6"><div className="h-4 bg-muted rounded w-48" /></td>
                                    <td className="px-4 sm:px-6 py-6"><div className="h-4 bg-muted rounded w-20" /></td>
                                    <td className="px-4 sm:px-6 py-6"><div className="h-4 bg-muted rounded w-16" /></td>
                                    <td className="px-4 sm:px-6 py-6"><div className="h-4 bg-muted rounded w-24 ml-auto" /></td>
                                </tr>
                            ))
                        ) : users?.map((user) => (
                            <tr key={user.id} className="hover:bg-muted/20 transition-colors">
                                <td className="px-4 sm:px-6 py-4">
                                    <div className="flex items-center gap-3">
                                        <div className="w-10 h-10 rounded-full bg-primary/10 flex items-center justify-center text-primary font-bold">
                                            {user.email[0].toUpperCase()}
                                        </div>
                                        <div>
                                            <div className="font-medium">{user.email.split('@')[0]}</div>
                                            <div className="text-xs text-muted-foreground">{user.email}</div>
                                        </div>
                                    </div>
                                </td>
                                <td className="px-4 sm:px-6 py-4">
                                    {getRoleBadge(user)}
                                </td>
                                <td className="px-4 sm:px-6 py-4">
                                    <div className="flex items-center gap-1.5 text-xs font-bold">
                                        {user.email_verified ? (
                                            <>
                                                <CheckCircle2 className="w-3.5 h-3.5 text-green-500" />
                                                <span className="text-green-600 uppercase">Verified</span>
                                            </>
                                        ) : (
                                            <>
                                                <AlertCircle className="w-3.5 h-3.5 text-amber-500" />
                                                <span className="text-amber-600 uppercase">Pending Verification</span>
                                            </>
                                        )}
                                    </div>
                                </td>
                                <td className="px-4 sm:px-6 py-4 text-right">
                                    <div className="flex justify-end gap-2">
                                        {!user.email_verified && (
                                            <Button
                                                variant="ghost" size="icon"
                                                title="Resend Invitation"
                                                onClick={() => handleResendInvite(user.id)}
                                                disabled={isResending === user.id}
                                                className="h-11 w-11 text-muted-foreground hover:text-primary hover:bg-primary/5"
                                            >
                                                {isResending === user.id ? (
                                                    <RotateCw className="w-4 h-4 animate-spin text-primary" />
                                                ) : (
                                                    <RefreshCw className="w-4 h-4" />
                                                )}
                                            </Button>
                                        )}
                                        <Button
                                            variant="ghost" size="icon"
                                            onClick={() => openEditModal(user)}
                                            className="h-11 w-11 text-muted-foreground hover:text-primary hover:bg-primary/5"
                                        >
                                            <Edit2 className="w-4 h-4" />
                                        </Button>
                                    </div>
                                </td>
                            </tr>
                        ))}
                    </tbody>
                </table>
            </div>
        </div>
    );
}
