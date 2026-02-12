import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import {  Loader2, ArrowRight, AlertCircle } from 'lucide-react';
import { useAuthStore } from '../../lib/auth';
import { AuthLayout } from './AuthLayout';
import { Button } from '../../components/ui/button';

export function WelcomingPage() {
    const navigate = useNavigate();
    const { login, isLoading, isAuthenticated } = useAuthStore();
    const [error, setError] = useState('');

    React.useEffect(() => {
        console.log('isAuthenticated:', isAuthenticated);
        if (isAuthenticated) {
            navigate('/');
        }
    }, [isAuthenticated, navigate]);

    const handleLogin = async () => {
        try {
            await login();
        // eslint-disable-next-line @typescript-eslint/no-explicit-any
        } catch (err: any) {
            setError('Failed to initiate secure login. Please try again.');
        }
    };

    return (
    <AuthLayout
        title="Welcome to Your AI Workspace"
        subtitle="Where intelligent agents help you move faster and smarter"
    >
        <div className="relative space-y-10">

            {/* Soft Background Glow */}
            <div className="absolute inset-0 -z-10 flex justify-center">
                <div className="w-[500px] h-[500px] bg-primary/10 blur-3xl rounded-full opacity-40"></div>
            </div>

            {/* Welcome Card */}
            <div className="relative p-8 rounded-3xl border border-border/40 bg-background/60 backdrop-blur-xl shadow-xl shadow-primary/5 transition-all">

                <div className="text-center space-y-4">
                    <div className="inline-flex items-center gap-2 px-4 py-1.5 bg-primary/10 text-primary text-xs font-semibold rounded-full uppercase tracking-widest">
                        Secure Access Portal
                    </div>

                    <div className="space-y-2">
                        <h2 className="text-2xl font-bold tracking-tight">
                            Welcome Back 
                        </h2>
                        <p className="text-sm text-muted-foreground leading-relaxed max-w-sm mx-auto">
                            Sign in to access your AI agents, workflows, and corporate tools — all secured through our trusted identity provider.
                        </p>
                    </div>
                </div>
            </div>

            {/* Error Message */}
            {error && (
                <div className="p-4 bg-red-50 border border-red-200 text-red-600 text-sm rounded-2xl flex items-center gap-3 animate-in fade-in slide-in-from-top-1">
                    <AlertCircle className="w-4 h-4 flex-shrink-0" />
                    <p>{error}</p>
                </div>
            )}

            {/* CTA Section */}
            <div className="space-y-6">

                <Button
                    onClick={handleLogin}
                    disabled={isLoading}
                    size="lg"
                    className="w-full h-14 text-base font-semibold rounded-2xl transition-all 
                               bg-primary hover:bg-primary/90 
                               shadow-lg shadow-primary/20 
                               hover:scale-[1.02] 
                               active:scale-[0.98]"
                >
                    {isLoading ? (
                        <Loader2 className="w-5 h-5 animate-spin" />
                    ) : (
                        <div className="flex items-center justify-center gap-3">
                            Enter My Workspace
                            <ArrowRight className="w-5 h-5 transition-transform group-hover:translate-x-1" />
                        </div>
                    )}
                </Button>

                {/* Secondary Links */}
                <div className="flex flex-col items-center gap-4">

                    <div className="flex items-center gap-2 text-sm">
                        <span className="text-muted-foreground">New here?</span>
                        <Link 
                            to="/signup" 
                            className="text-primary font-semibold hover:underline"
                        >
                            Start your free trial
                        </Link>
                    </div>

                    <div className="w-full flex items-center gap-4">
                        <div className="h-[1px] flex-1 bg-border/40"></div>
                        <span className="text-[11px] text-muted-foreground uppercase tracking-widest">
                            256-bit Encrypted Session
                        </span>
                        <div className="h-[1px] flex-1 bg-border/40"></div>
                    </div>
                </div>

            </div>
        </div>
    </AuthLayout>
);

}

