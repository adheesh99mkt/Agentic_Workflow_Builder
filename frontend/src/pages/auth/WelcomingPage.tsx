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
        <div className="relative space-y-2 sm:space-y-4">

            <div className="absolute inset-0 -z-10 flex justify-center">
                <div className="w-[320px] h-[320px] sm:w-[500px] sm:h-[500px] bg-primary/5 blur-3xl rounded-md"></div>
            </div>

            {/* Welcome Card — matches Keycloak form card style */}
            <div className="relative p-5 sm:p-8 rounded-xl border border-border bg-card shadow-sm transition-all">

                <div className="text-center space-y-4">
                    <div className="inline-flex items-center gap-2 px-4 py-1.5 text-sm font-semibold rounded-md tracking-widest"
                         style={{ color: "hsl(var(--primary))" }}>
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
                <div className="p-4 rounded-xl border flex items-start gap-3 text-sm bg-red-50 border-red-100 text-red-700">
                    <AlertCircle className="w-4 h-4 flex-shrink-0 mt-0.5" />
                    <p>{error}</p>
                </div>
            )}

            {/* CTA Section */}
            <div className="space-y-3">

               <Button
                    onClick={handleLogin}
                    disabled={isLoading}
                    className="inline-flex items-center justify-center whitespace-nowrap rounded-md text-sm font-semibold transition-colors h-11 px-4 py-2 w-full bg-primary text-primary-foreground hover:opacity-90 disabled:pointer-events-none disabled:opacity-50"
                >
                {isLoading ? (
                    <Loader2 className="w-5 h-5 animate-spin" />
                ) : (
                    <div className="flex items-center justify-center gap-2">
                        Get Started
                        <ChevronsRight className="w-5 h-5" />
                    </div>
                )}
                </Button>

                {/* Secondary Links */}
                <div className="pt-4 border-t border-border text-center">
                    <span className="text-sm text-muted-foreground">New here? </span>
                    <Link
                        to="/signup"
                        className="text-sm font-medium text-primary hover:underline"
                    >
                        Create Account
                    </Link>
                </div>

            </div>
        </div>
    </AuthLayout>
);
}