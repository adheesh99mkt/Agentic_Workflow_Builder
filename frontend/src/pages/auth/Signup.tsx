import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Mail, Lock, Loader2, User, Building2, AlertCircle, CheckCircle2, Eye, EyeOff } from 'lucide-react';
import { useAuthStore } from '../../lib/auth';
import { AuthLayout } from './AuthLayout';
import { Button } from '../../components/ui/button';

export function Signup() {
    const navigate = useNavigate();
    const { login, customSignup, isLoading } = useAuthStore();
    const [showPassword, setShowPassword] = useState(false);
    const [showConfirmPassword, setShowConfirmPassword] = useState(false);

    const [formData, setFormData] = useState({
        first_name: '',
        last_name: '',
        email: '',
        password: '',
        confirm_password: '',
        workspace_name: ''
    });

    const [error, setError] = useState('');
    const [success, setSuccess] = useState(false);
    const [touched, setTouched] = useState<Record<string, boolean>>({});

    const validateEmail = (email: string) => {
        return String(email)
            .toLowerCase()
            .match(
                /^(([^<>()[\]\\.,;:\s@"]+(\.[^<>()[\]\\.,;:\s@"]+)*)|(".+"))@((\[[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}\])|(([a-zA-Z\-0-9]+\.)+[a-zA-Z]{2,}))$/
            );
    };

    const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
        const { name, value } = e.target;
        setFormData(prev => ({ ...prev, [name]: value }));
        setTouched(prev => ({ ...prev, [name]: true }));
        if (error) setError('');
    };

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        setError('');

        // 1. Basic Format Validation
        if (!validateEmail(formData.email)) {
            setError('Please enter a valid business email address');
            return;
        }

        // 2. Password Length Check
        if (formData.password.length < 8) {
            setError('Password must be at least 8 characters long');
            return;
        }

        // 3. Password Match Check
        if (formData.password !== formData.confirm_password) {
            setError('Passwords do not match. Please verify your entries.');
            return;
        }

        try {
            const signupData = {
                first_name: formData.first_name,
                last_name: formData.last_name,
                email: formData.email,
                password: formData.password,
                workspace_name: formData.workspace_name || `${formData.first_name}'s Workspace`,
                workspace_slug: (formData.workspace_name || `${formData.first_name}'s Workspace`)
                    .toLowerCase()
                    .replace(/\s+/g, '-')
                    .replace(/[^a-z0-9-]/g, '')
            };

            await customSignup(signupData);
            setSuccess(true);
            // Removed auto-redirect - user stays on success card until they click "Go to Login"
        } catch (err: any) {
            setError(err.message || 'Signup failed. This email might already be registered.');
        }
    };

    if (success) {
        return (
            <AuthLayout
                title="Verify your email"
                subtitle="We've sent a verification link to your inbox"
            >
                <div className="text-center space-y-6 py-4">
                    <div className="w-16 h-16 bg-green-100 text-green-600 rounded-full flex items-center justify-center mx-auto">
                        <CheckCircle2 className="w-10 h-10" />
                    </div>
                    <div className="space-y-2">
                        <p className="text-muted-foreground">
                            Account created for <strong>{formData.email}</strong>.
                        </p>
                        <p className="text-sm text-muted-foreground">
                            Please check your email and click the verification link to activate your account.
                        </p>
                    </div>
                    <Button variant="outline" className="w-full" onClick={() => navigate('/login')}>
                        Go to Login
                    </Button>
                </div>
            </AuthLayout>
        );
    }

    return (
        <AuthLayout
            title="Create your account"
            subtitle="Join the AI Agent Builder platform"
        >
            <form onSubmit={handleSubmit} className="space-y-4">
                <div className="grid grid-cols-2 gap-4">
                    <div className="space-y-2">
                        <label className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">First Name</label>
                        <div className="relative">
                            <User className="absolute left-3 top-2.5 h-4 w-4 text-muted-foreground" />
                            <input
                                name="first_name"
                                type="text"
                                required
                                className="w-full pl-9 pr-4 py-2 bg-secondary/50 border border-border rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-primary/20"
                                placeholder="John"
                                value={formData.first_name}
                                onChange={handleChange}
                            />
                        </div>
                    </div>
                    <div className="space-y-2">
                        <label className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">Last Name</label>
                        <div className="relative">
                            <User className="absolute left-3 top-2.5 h-4 w-4 text-muted-foreground" />
                            <input
                                name="last_name"
                                type="text"
                                required
                                className="w-full pl-9 pr-4 py-2 bg-secondary/50 border border-border rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-primary/20"
                                placeholder="Doe"
                                value={formData.last_name}
                                onChange={handleChange}
                            />
                        </div>
                    </div>
                </div>

                <div className="space-y-2">
                    <label className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">Email</label>
                    <div className="relative group">
                        <Mail className={`absolute left-3 top-2.5 h-4 w-4 transition-colors ${touched.email && !validateEmail(formData.email) ? 'text-red-500' : 'text-muted-foreground group-focus-within:text-primary'}`} />
                        <input
                            name="email"
                            type="email"
                            required
                            className={`w-full pl-9 pr-4 py-2 bg-secondary/50 border rounded-xl text-sm focus:outline-none focus:ring-2 transition-all ${touched.email && !validateEmail(formData.email) ? 'border-red-300 focus:ring-red-100' : 'border-border focus:ring-primary/20'}`}
                            placeholder="john@example.com"
                            value={formData.email}
                            onChange={handleChange}
                            onBlur={() => setTouched(prev => ({ ...prev, email: true }))}
                        />
                    </div>
                    {touched.email && !validateEmail(formData.email) && (
                        <p className="text-[10px] text-red-500 font-medium pl-1">Please enter a valid email address.</p>
                    )}
                </div>

                <div className="space-y-2">
                    <label className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">Workspace Name</label>
                    <div className="relative group">
                        <Building2 className="absolute left-3 top-2.5 h-4 w-4 text-muted-foreground transition-colors group-focus-within:text-primary" />
                        <input
                            name="workspace_name"
                            type="text"
                            className="w-full pl-9 pr-4 py-2 bg-secondary/50 border border-border rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-primary/20 transition-all"
                            placeholder="Acme Corp (Optional)"
                            value={formData.workspace_name}
                            onChange={handleChange}
                        />
                    </div>
                </div>

                <div className="grid grid-cols-2 gap-4">
                    <div className="space-y-2">
                        <label className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">Password</label>
                        <div className="relative group">
                            <Lock className={`absolute left-3 top-2.5 h-4 w-4 transition-colors ${touched.password && formData.password.length < 8 ? 'text-red-500' : 'text-muted-foreground group-focus-within:text-primary'}`} />
                            <input
                                name="password"
                                type={showPassword ? "text" : "password"}
                                required
                                className={`w-full pl-9 pr-10 py-2 bg-secondary/50 border rounded-xl text-sm focus:outline-none focus:ring-2 transition-all ${touched.password && formData.password.length < 8 ? 'border-red-300 focus:ring-red-100' : 'border-border focus:ring-primary/20'}`}
                                placeholder="••••••••"
                                value={formData.password}
                                onChange={handleChange}
                                onBlur={() => setTouched(prev => ({ ...prev, password: true }))}
                            />
                            <button
                                type="button"
                                onClick={() => setShowPassword(!showPassword)}
                                className="absolute right-3 top-2.5 text-muted-foreground hover:text-primary transition-colors"
                            >
                                {showPassword ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
                            </button>
                        </div>
                    </div>
                    <div className="space-y-2">
                        <label className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">Confirm</label>
                        <div className="relative group">
                            <Lock className={`absolute left-3 top-2.5 h-4 w-4 transition-colors ${touched.confirm_password && formData.password !== formData.confirm_password ? 'text-red-500' : 'text-muted-foreground group-focus-within:text-primary'}`} />
                            <input
                                name="confirm_password"
                                type={showConfirmPassword ? "text" : "password"}
                                required
                                className={`w-full pl-9 pr-10 py-2 bg-secondary/50 border rounded-xl text-sm focus:outline-none focus:ring-2 transition-all ${touched.confirm_password && formData.password !== formData.confirm_password ? 'border-red-300 focus:ring-red-100' : 'border-border focus:ring-primary/20'}`}
                                placeholder="••••••••"
                                value={formData.confirm_password}
                                onChange={handleChange}
                                onBlur={() => setTouched(prev => ({ ...prev, confirm_password: true }))}
                            />
                            <button
                                type="button"
                                onClick={() => setShowConfirmPassword(!showConfirmPassword)}
                                className="absolute right-3 top-2.5 text-muted-foreground hover:text-primary transition-colors"
                            >
                                {showConfirmPassword ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
                            </button>
                        </div>
                    </div>
                </div>

                {error && (
                    <div className="p-3 bg-red-50 border border-red-100 text-red-600 text-xs rounded-xl flex items-center gap-2 animate-in fade-in slide-in-from-top-1">
                        <AlertCircle className="w-4 h-4 flex-shrink-0" />
                        {error}
                    </div>
                )}

                <Button
                    type="submit"
                    disabled={isLoading}
                    className="w-full h-11 text-sm font-bold rounded-xl mt-2 transition-all hover:scale-[1.01] active:scale-[0.99]"
                >
                    {isLoading ? (
                        <>
                            <Loader2 className="w-4 h-4 animate-spin mr-2" />
                            Creating Account...
                        </>
                    ) : (
                        'Create Workspace'
                    )}
                </Button>

                <div className="text-center text-sm pt-2">
                    <span className="text-muted-foreground text-xs">Already have an account? </span>
                    <button
                        type="button"
                        onClick={() => login()}
                        className="text-primary hover:underline font-bold text-xs uppercase tracking-wider"
                    >
                        Sign in
                    </button>
                </div>
            </form>
        </AuthLayout>
    );
}

