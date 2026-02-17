/* eslint-disable @typescript-eslint/no-explicit-any */
import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Loader2, Building2, CheckCircle2 } from 'lucide-react';
import { useAuthStore } from '../../lib/auth';
import { AuthLayout } from './AuthLayout';

export function Onboarding() {
    const navigate = useNavigate();
    const { completeOnboarding, isLoading, user } = useAuthStore();
    const [workspaceName, setWorkspaceName] = useState('');
    const [error, setError] = useState<string | null>(null);

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        if (!workspaceName.trim()) return;
        setError(null);

        try {
            await completeOnboarding(workspaceName);
            navigate('/');
        } catch (err: any) {
            setError(err.message || 'Failed to setup workspace');
        }
    };

    return (
        <AuthLayout
            title="Setup your Workspace"
            subtitle={`Hi ${user?.name || 'there'}! Let's get your environment ready.`}
        >
            <form onSubmit={handleSubmit} className="space-y-6">
                {error && (
                    <div className="p-3 text-sm bg-destructive/10 border border-destructive/20 text-destructive rounded-md">
                        {error}
                    </div>
                )}
                <div className="space-y-2">
                    <label className="text-sm font-medium">Workspace Name</label>
                    <div className="relative">
                        <Building2 className="absolute left-3 top-3 h-4 w-4 text-muted-foreground" />
                        <input
                            type="text"
                            required
                            className="w-full pl-9 pr-4 h-11 bg-secondary/50 border border-border rounded-md focus:outline-none focus:ring-2 focus:ring-primary"
                            placeholder="Acme Corp"
                            value={workspaceName}
                            onChange={(e) => setWorkspaceName(e.target.value)}
                        />
                    </div>
                    <p className="text-xs text-muted-foreground">
                        This will be your shared environment for agents and templates.
                    </p>
                </div>

                <div className="bg-secondary/20 p-4 rounded-md border border-border/50">
                    <h4 className="text-sm font-semibold mb-2">What you'll get:</h4>
                    <ul className="space-y-2 text-sm text-muted-foreground">
                        <li className="flex items-center gap-2">
                            <CheckCircle2 className="w-4 h-4 text-green-500" />
                            Shared Agent Library
                        </li>
                        <li className="flex items-center gap-2">
                            <CheckCircle2 className="w-4 h-4 text-green-500" />
                            Team Collaboration
                        </li>
                        <li className="flex items-center gap-2">
                            <CheckCircle2 className="w-4 h-4 text-green-500" />
                            Secure Execution Environment
                        </li>
                    </ul>
                </div>

                <button
                    type="submit"
                    disabled={isLoading}
                    className="w-full bg-primary text-primary-foreground h-11 rounded-md hover:opacity-90 transition-opacity inline-flex items-center justify-center gap-2"
                >
                    {isLoading ? (
                        <Loader2 className="w-4 h-4 animate-spin" />
                    ) : (
                        'Complete Setup'
                    )}
                </button>
            </form>
        </AuthLayout>
    );
}
