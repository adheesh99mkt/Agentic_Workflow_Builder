import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import {  Loader2, ChevronsRight, AlertCircle, ShieldCheck } from 'lucide-react';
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
        <div className="relative space-y-4 sm:space-y-6">

            {/* Soft Background Glow */}
            <div className="absolute inset-0 -z-10 flex justify-center">
                <div className="w-[320px] h-[320px] sm:w-[500px] sm:h-[500px] bg-primary/10 blur-3xl rounded-md"></div>
            </div>

            {/* Welcome Card */}
            <div className="relative p-5 sm:p-6 rounded-md border border-primary/20 border-separate bg-primary-foreground shadow-md shadow-primary/20 transition-all">

                <div className="text-center space-y-4">
                    <div className="inline-flex items-center gap-2 px-4 py-1.5 text-primary/40 text-sm font-semibold rounded-md tracking-widest">
                        <ShieldCheck className="w-5 h-5"/> Smart and Secure 
                    </div>

                    <div className="space-y-2">
                        <h2 className="text-lg font-semibold tracking-tight">
                            Ready to get started with our AI workspace?
                        </h2>
                        <p className="text-xs text-muted-foreground leading-relaxed max-w-sm mx-auto">
                            Sign in to access your AI agents, workflows, and corporate tools — all secured through our trusted identity provider.
                        </p>
                    </div>
                </div>
            </div>

            {/* Error Message */}
            {error && (
                <div className="p-4 bg-red-50 border border-red-200 text-red-600 text-sm rounded-md flex items-center gap-3 animate-in fade-in slide-in-from-top-1">
                    <AlertCircle className="w-4 h-4 flex-shrink-0" />
                    <p>{error}</p>
                </div>
            )}

            {/* CTA Section */}
            <div className="space-y-3">

               <Button
                    onClick={handleLogin}
                    disabled={isLoading}
                    className="w-full bg-primary-foreground text-primary text-sm font-semibold  border border-primary/20 border-separate group group-hover:text-primary-foreground group-hover:bg-primary disabled:bg-primary/50 disabled:text-muted-foreground hover:bg-primary shadow-md shadow-primary/20 transition-all"
                >
                {isLoading ? (
                    <Loader2 className="w-5 h-5 animate-spin" />
                ) : (
                    <div className="flex items-center justify-center gap-2 group-hover:text-primary-foreground transition-colors">
                        Get Started
                        <ChevronsRight className="w-5 h-5 transition-transform group-hover:translate-x-2" />
                    </div>
                )}
                </Button>

                {/* Secondary Links */}
                <div className="flex flex-col items-center gap-2">

                    <div className="flex items-center gap-2 text-sm">
                        <span className="text-muted-foreground">New here?</span>
                        <Link 
                            to="/signup" 
                            className="text-primary/30 font-semibold hover:text-primary transition-colors underline-offset-4 group-hover:text-primary-foreground group-hover:underline shadow-ld"
                        >
                            Start your free trial
                        </Link>
                    </div>

                    <div className="w-full flex items-center gap-4">
                        <div className="h-[1px] flex-1 bg-border/40"></div>
                        <span className="text-[10px] sm:text-[11px] text-muted-foreground tracking-widest text-center">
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

