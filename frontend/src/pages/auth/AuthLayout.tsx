import React from 'react';

export function AuthLayout({ children, title, subtitle }: { children: React.ReactNode, title: string, subtitle: string }) {
    return (
        <div className="min-h-screen bg-background flex flex-col items-center justify-center p-4">
            <div className="w-full max-w-md space-y-8">
                <div className="text-center space-y-2">
                    <div className="flex justify-center mb-6">
                        <div className="w-12 h-12 bg-primary rounded-xl flex items-center justify-center">
                            <span className="text-primary-foreground font-bold text-xl">AI</span>
                        </div>
                    </div>
                    <h2 className="text-3xl font-bold tracking-tight text-foreground">{title}</h2>
                    <p className="text-muted-foreground">{subtitle}</p>
                </div>

                <div className="bg-card border border-border rounded-xl p-8 shadow-sm">
                    {children}
                </div>
                
                <div className="text-center text-sm text-muted-foreground">
                    &copy; 2026 Agentic workflow builder. All rights reserved.
                </div>
            </div>
        </div>
    );
}
