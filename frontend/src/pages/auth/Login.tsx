import { Loader2, ArrowRight } from 'lucide-react';
import { useAuthStore } from '../../lib/auth';
import { AuthLayout } from './AuthLayout';

export function Login() {
    const { login, isLoading } = useAuthStore();

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        await login();
    };

    return (
        <AuthLayout
            title="Welcome back"
            subtitle="Sign in to your workspace with Keycloak"
        >
            <div className="space-y-4">
                <button
                    onClick={handleSubmit}
                    disabled={isLoading}
                    className="w-full bg-primary text-primary-foreground py-3 rounded-md hover:opacity-90 transition-opacity flex items-center justify-center gap-2 font-medium"
                >
                    {isLoading ? (
                        <Loader2 className="w-5 h-5 animate-spin" />
                    ) : (
                        <>
                            Sign In with Keycloak <ArrowRight className="w-5 h-5" />
                        </>
                    )}
                </button>

                <div className="text-center text-sm">
                    <span className="text-muted-foreground">New to the platform? </span>
                    <button onClick={() => useAuthStore.getState().signup()} className="text-primary hover:underline font-medium">
                        Create account
                    </button>
                </div>
            </div>
        </AuthLayout>
    );
}
