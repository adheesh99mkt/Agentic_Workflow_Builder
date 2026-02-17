import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Mail, Lock, Loader2, User, Building2, AlertCircle, CheckCircle2, Eye, EyeOff } from 'lucide-react';
import { useAuthStore } from '../../lib/auth';
import { AuthLayout } from './AuthLayout';
import { Button } from '../../components/ui/button';
import { Input } from '../../components/ui/input';

export function Signup() {
    const navigate = useNavigate();
    const { customSignup, isLoading } = useAuthStore();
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
        // eslint-disable-next-line @typescript-eslint/no-explicit-any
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
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                    <Input
                        name="first_name"
                        type="text"
                        required
                        label="First Name"
                        labelClassName="text-xs font-semibold tracking-wider"
                        value={formData.first_name}
                        onChange={handleChange}
                        placeholder="Enter your first name"
                        iconLeft={<User className="h-4 w-4" />}
                    />
                    <Input
                        name="last_name"
                        type="text"
                        required
                        label="Last Name"
                        labelClassName="text-xs font-semibold tracking-wider"
                        value={formData.last_name}
                        onChange={handleChange}
                        placeholder="Enter your last name"
                        iconLeft={<User className="h-4 w-4" />}
                    />
                </div>

                <Input
                    name="email"
                    type="email"
                    required
                    label="Email"
                    labelClassName="text-xs font-semibold tracking-wider"
                    value={formData.email}
                    onChange={handleChange}
                    placeholder="Enter your email address"
                    iconLeft={<Mail className="h-4 w-4" />}
                    error={touched.email && !validateEmail(formData.email) ? 'Please enter a valid email address.' : undefined}
                    onBlur={() => setTouched(prev => ({ ...prev, email: true }))}
                />

                <Input
                    name="workspace_name"
                    type="text"
                    label="Workspace Name"
                    labelClassName="text-xs font-semibold tracking-wider"
                    value={formData.workspace_name}
                    onChange={handleChange}
                    placeholder="Enter your workspace name"
                    iconLeft={<Building2 className="h-4 w-4" />}
                />

                <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                    <div className="relative">
                        <Input
                            name="password"
                            type={showPassword ? "text" : "password"}
                            required
                            label="Password"
                            labelClassName="text-xs font-semibold tracking-wider"
                            value={formData.password}
                            onChange={handleChange}
                            placeholder="••••••••"
                            iconLeft={<Lock className="h-4 w-4" />}
                            iconRight={showPassword ? <EyeOff onClick={() => setShowPassword(!showPassword)} className="h-4 w-4" /> : <Eye onClick={() => setShowPassword(!showPassword)} className="h-4 w-4" />}
                            error={touched.password && formData.password.length < 8 ? 'Password must be at least 8 characters long' : undefined}
                            onBlur={() => setTouched(prev => ({ ...prev, password: true }))}
                        />
                    </div>
                    <div className="relative">
                        <Input
                            name="confirm_password"
                            type={showConfirmPassword ? "text" : "password"}
                            required
                            label="Confirm Password"
                            labelClassName="text-xs font-semibold tracking-wider"
                            value={formData.confirm_password}
                            onChange={handleChange}
                            placeholder="••••••••"
                            iconLeft={<Lock className="h-4 w-4" />}
                            iconRight={showConfirmPassword ? <EyeOff onClick={() => setShowConfirmPassword(!showConfirmPassword)} className="h-4 w-4" /> : <Eye onClick={() => setShowConfirmPassword(!showConfirmPassword)} className="h-4 w-4" />}
                            error={touched.confirm_password && formData.password !== formData.confirm_password ? 'Passwords do not match. Please verify your entries.' : undefined}
                            onBlur={() => setTouched(prev => ({ ...prev, confirm_password: true }))}
                        />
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
                    <Button
                        variant="link"
                        onClick={() => navigate('/login')}
                        className="text-primary hover:underline font-bold text-xs tracking-wider p-0 h-auto"
                    >
                        Sign in
                    </Button>
                </div>
            </form>
        </AuthLayout>
    );
}

