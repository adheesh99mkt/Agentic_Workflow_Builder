import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Lock, Loader2, ArrowRight, Mail, AlertCircle } from 'lucide-react';
import { useAuthStore } from '../../lib/auth';
import { AuthLayout } from './AuthLayout';
import { Button } from '../../components/ui/button';

export function Login() {
    const navigate = useNavigate();
    const { login, isLoading, isAuthenticated } = useAuthStore();
    const [error, setError] = useState('');

    // Redirect if already authenticated
    React.useEffect(() => {
        if (isAuthenticated) {
            navigate('/');
        }
    }, [isAuthenticated, navigate]);

    const handleLogin = async () => {
        try {
            await login();
        } catch (err: any) {
            setError('Failed to initiate secure login. Please try again.');
        }
    };

    return (
        <AuthLayout
            title="AI Agent Platform"
            subtitle="The intelligent gateway to your corporate workspace"
        >
            <div className="space-y-8">
                <div className="relative group p-6 bg-gradient-to-br from-primary/5 via-primary/[0.02] to-transparent rounded-2xl border border-primary/10 transition-all hover:border-primary/20">
                    <div className="absolute -top-3 left-1/2 -translate-x-1/2 px-3 py-1 bg-primary text-[10px] font-bold text-primary-foreground rounded-full tracking-widest uppercase shadow-sm">
                        Secure Access
                    </div>

                    <div className="space-y-4 text-center">
                        <div className="space-y-2">
                            <p className="text-sm text-foreground font-semibold">Welcome Back</p>
                            <p className="text-xs text-muted-foreground leading-relaxed px-4">
                                Authenticate via our secure identity provider to access your agents, data, and workflows.
                            </p>
                        </div>
                    </div>
                </div>

                {error && (
                    <div className="p-4 bg-red-50 border border-red-100 text-red-600 text-xs rounded-xl flex items-center gap-3 animate-in fade-in slide-in-from-top-1">
                        <AlertCircle className="w-4 h-4 flex-shrink-0" />
                        <p>{error}</p>
                    </div>
                )}

                <div className="space-y-4">
                    <Button
                        onClick={handleLogin}
                        disabled={isLoading}
                        size="lg"
                        className="w-full h-14 text-base font-bold rounded-xl transition-all hover:scale-[1.02] hover:shadow-xl hover:shadow-primary/20 active:scale-[0.98] group"
                    >
                        {isLoading ? (
                            <Loader2 className="w-5 h-5 animate-spin" />
                        ) : (
                            <div className="flex items-center justify-center gap-3">
                                Sign In to Workspace
                                <ArrowRight className="w-5 h-5 transition-transform group-hover:translate-x-1" />
                            </div>
                        )}
                    </Button>

                    <div className="flex flex-col items-center gap-4 pt-2">
                        <div className="flex items-center gap-2 text-xs">
                            <span className="text-muted-foreground">New here?</span>
                            <Link to="/signup" className="text-primary hover:underline font-bold uppercase tracking-wider">
                                Start Your Trial
                            </Link>
                        </div>

                        <div className="w-full flex items-center gap-4">
                            <div className="h-[1px] flex-1 bg-border/50"></div>
                            <span className="text-[10px] text-muted-foreground font-medium uppercase tracking-[0.2em]">Protected Session</span>
                            <div className="h-[1px] flex-1 bg-border/50"></div>
                        </div>
                    </div>
                </div>
            </div>
        </AuthLayout>
    );
}

