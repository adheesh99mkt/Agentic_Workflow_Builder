import React, { useState, useEffect } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import {
  Mail, Lock, Loader2, User, Building2, AlertCircle, CheckCircle2,
  Eye, EyeOff, Users, Building, Globe, ChevronsRight, ChevronsLeft
} from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';
import { useAuthStore } from '../../lib/auth';
import api from '../../services/api';
import { AuthLayout } from './AuthLayout';
import { Button } from '../../components/ui/button';
import { Input } from '../../components/ui/input';
import { SearchSelect } from '../../components/ui/search-select';

type SignupPurpose = 'own_organization' | 'join_team' | 'integrate_app' | null;

interface Workspace { id: string; name: string; slug: string; }
interface WorkspaceApiResponse {
  id: string; name: string; slug: string; status: string;
  db_type: string; schema_version: number; created_at: string; updated_at: string;
}
interface CustomRole { id: string; name: string; description: string; }
interface WorkspaceRoleApiResponse {
  id: string; name: string; description: string | null;
  is_system_role: boolean; master_role_name: string | null;
}

const PURPOSE_OPTIONS = [
  {
    key: 'own_organization' as const,
    icon: Building,
    title: 'My Organization',
    desc: 'Create a workspace and manage your team',
  },
  {
    key: 'join_team' as const,
    icon: Users,
    title: 'Join a Team',
    desc: 'Join an existing organization',
  },
  {
    key: 'integrate_app' as const,
    icon: Globe,
    title: 'App Integration',
    desc: 'Connect your application as a consumer',
  },
] as const;

const STEP_MAP = { purpose: 1, workspace: 2, details: 2, success: 3 } as const;

export function EnhancedSignup() {
  const navigate = useNavigate();
  const { customSignup, isLoading } = useAuthStore();
  const [step, setStep] = useState<'purpose' | 'details' | 'workspace' | 'success'>('purpose');
  const [purpose, setPurpose] = useState<SignupPurpose>(null);
  const [showPassword, setShowPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState(false);
  const [workspaces, setWorkspaces] = useState<Workspace[]>([]);
  const [customRoles, setCustomRoles] = useState<CustomRole[]>([]);
  const [selectedWorkspace, setSelectedWorkspace] = useState<Workspace | null>(null);
  const [selectedRole, setSelectedRole] = useState<string>('workspace_user');
  const [formData, setFormData] = useState({
    first_name: '', last_name: '', email: '',
    password: '', confirm_password: '',
    workspace_name: '', workspace_id: '',
  });
  const [error, setError] = useState('');
  const [touched, setTouched] = useState<Record<string, boolean>>({});

  useEffect(() => {
    if (purpose === 'join_team') fetchWorkspaces();
  }, [purpose]);

  const fetchWorkspaces = async () => {
    try {
      const res = await api.get<WorkspaceApiResponse[]>('/workspaces/public');
      setWorkspaces(res.data.map(ws => ({ id: ws.id, name: ws.name, slug: ws.slug })));
    } catch {
      setError('Unable to load workspaces. Please try again.');
    }
  };

  const fetchCustomRoles = async (ws: Workspace) => {
    try {
      const res = await api.get<WorkspaceRoleApiResponse[]>(`/roles/public/workspace/${ws.id}`);
      setCustomRoles(
        res.data.filter(r => !r.is_system_role).map(r => ({
          id: r.id, name: r.name, description: r.description || '',
        }))
      );
    } catch {
      setCustomRoles([]);
    }
  };

  const validateEmail = (email: string) => /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);

  const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) => {
    const { name, value } = e.target;
    setFormData(prev => ({ ...prev, [name]: value }));
    setTouched(prev => ({ ...prev, [name]: true }));
    if (error) setError('');
  };

  const handleWorkspaceSelect = (workspace: Workspace) => {
    setSelectedWorkspace(workspace);
    setFormData(prev => ({ ...prev, workspace_id: workspace.id, workspace_name: workspace.name }));
    fetchCustomRoles(workspace);
  };

  const handlePurposeSelect = (selected: NonNullable<SignupPurpose>) => {
    setPurpose(selected);
    if (selected === 'join_team') {
      setStep('workspace');
      setSelectedRole('workspace_user');
    } else {
      setStep('details');
      setSelectedRole(selected === 'own_organization' ? 'workspace_admin' : 'consumer_admin');
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    if (!validateEmail(formData.email)) { setError('Enter a valid email address.'); return; }
    if (formData.password.length < 8)   { setError('Password must be at least 8 characters.'); return; }
    if (formData.password !== formData.confirm_password) { setError('Passwords do not match.'); return; }
    if (purpose === 'join_team' && !selectedWorkspace)   { setError('Please select a workspace.'); return; }

    try {
      await customSignup({
        first_name: formData.first_name,
        last_name: formData.last_name,
        email: formData.email,
        password: formData.password,
        workspace_name: formData.workspace_name || `${formData.first_name}'s Workspace`,
        workspace_slug: (formData.workspace_name || `${formData.first_name}'s Workspace`)
          .toLowerCase().replace(/\s+/g, '-').replace(/[^a-z0-9-]/g, ''),
        desired_role: selectedRole,
        workspace_id: formData.workspace_id || undefined,
      });
      setStep('success');
    } catch (err) {
      setError((err as Error).message || 'Signup failed. This email might already be registered.');
    }
  };

  // ── Step: purpose ──────────────────────────────────────────────────────────
  if (step === 'purpose') {
    return (
      <AuthLayout
        title="Create your account"
        subtitle="Choose how you want to get started"
        currentStep={STEP_MAP.purpose}
        totalSteps={3}
      >
        <AnimatePresence mode="wait">
          <motion.div
            key="purpose"
            initial={{ opacity: 0, y: 16 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -16 }}
            transition={{ duration: 0.3 }}
            className="bg-card border border-border rounded-xl shadow-sm overflow-hidden"
          >
            <div className="p-5 space-y-4">
              {PURPOSE_OPTIONS.map(({ key, icon: Icon, title, desc }, i) => (
                <motion.button
                  key={key}
                  initial={{ opacity: 0, x: -10 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: 0.08 * i }}
                  onClick={() => handlePurposeSelect(key)}
                  className="w-full flex items-center gap-3 p-3.5 rounded-md border border-border hover:border-primary/50 hover:bg-accent transition-colors text-left group"
                >
                  <div className="w-9 h-9 rounded-md bg-secondary flex items-center justify-center flex-shrink-0 group-hover:bg-primary/10 transition-colors">
                    <Icon className="w-4 h-4 text-muted-foreground group-hover:text-primary transition-colors" />
                  </div>
                  <div className="flex-1 min-w-0">
                    <div className="font-semibold text-sm text-foreground">{title}</div>
                    <div className="text-xs text-foreground/80 leading-snug">{desc}</div>
                  </div>
                  <ChevronsRight className="w-4 h-4 text-muted-foreground group-hover:text-primary transition-colors flex-shrink-0" />
                </motion.button>
              ))}
            </div>

            <div className="px-5 pb-5 border-t border-border pt-4 text-center">
              <span className="text-sm text-foreground/70">Already have an account? </span>
              <Link to="/login" className="text-sm font-semibold text-primary hover:text-primary/80 transition-colors">Sign in</Link>
            </div>
          </motion.div>
        </AnimatePresence>
      </AuthLayout>
    );
  }

  // ── Step: workspace (join_team) ────────────────────────────────────────────
  if (step === 'workspace') {
    return (
      <AuthLayout
        title="Join an Existing Team"
        subtitle="Select the organization you want to join"
        currentStep={STEP_MAP.workspace}
        totalSteps={3}
      >
        <AnimatePresence mode="wait">
          <motion.div
            key="workspace"
            initial={{ opacity: 0, y: 16 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -16 }}
            transition={{ duration: 0.3 }}
            className="bg-card border border-border rounded-xl shadow-sm overflow-hidden"
          >
            <div className="px-5 py-3.5 border-b border-border flex items-center gap-2">
              <button
                onClick={() => setStep('purpose')}
                className="text-muted-foreground hover:text-foreground transition-colors"
              >
                <ChevronsLeft className="w-5 h-5" />
              </button>
              <span className="text-sm font-medium text-foreground">Select workspace</span>
            </div>

            <div className="p-5 space-y-4">
              <div>
                <label className="block text-xs font-medium text-foreground mb-1.5">Workspace</label>
                <SearchSelect
                  options={workspaces.map(w => ({
                    value: w.id, label: w.name,
                    icon: <Building className="w-4 h-4" />,
                  }))}
                  value={selectedWorkspace?.id}
                  onChange={(value) => {
                    const ws = workspaces.find(w => w.id === value);
                    if (ws) handleWorkspaceSelect(ws);
                  }}
                  placeholder="Search workspaces…"
                  searchable
                />
              </div>

              {selectedWorkspace && (
                <motion.div
                  initial={{ opacity: 0, y: 8 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ duration: 0.2 }}
                >
                  <label className="block text-xs font-medium text-foreground mb-1.5">Role</label>
                  <SearchSelect
                    options={[
                      { value: 'workspace_user', label: 'Team Member — Standard permissions' },
                      ...customRoles.map(r => ({
                        value: r.id,
                        label: r.description ? `${r.name} — ${r.description}` : r.name,
                      })),
                    ]}
                    value={selectedRole}
                    onChange={setSelectedRole}
                    placeholder="Select a role…"
                    searchable
                  />
                </motion.div>
              )}

              <Button
                onClick={() => setStep('details')}
                disabled={!selectedWorkspace}
                className="w-full h-11 rounded-md bg-primary text-primary-foreground hover:bg-primary/90 disabled:opacity-50 font-semibold"
              >
                Continue
              </Button>
            </div>
          </motion.div>
        </AnimatePresence>
      </AuthLayout>
    );
  }

  // ── Step: success ──────────────────────────────────────────────────────────
  if (step === 'success') {
    return (
      <AuthLayout
        title="You're all set!"
        subtitle="Check your inbox to verify your email"
        currentStep={STEP_MAP.success}
        totalSteps={3}
      >
        <motion.div
          initial={{ opacity: 0, scale: 0.95 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ duration: 0.3 }}
          className="bg-card border border-border rounded-xl shadow-sm p-8 flex flex-col items-center text-center gap-6"
        >
          <motion.div
            className="relative"
            initial={{ scale: 0 }}
            animate={{ scale: 1 }}
            transition={{ type: 'spring', stiffness: 220, damping: 15, delay: 0.1 }}
          >
            <div className="w-20 h-20 rounded-full bg-success flex items-center justify-center text-white">
              <CheckCircle2 className="w-10 h-10" />
            </div>
            <div className="absolute inset-0 w-20 h-20 rounded-full bg-success/20 animate-ping" />
          </motion.div>

          <motion.div
            initial={{ opacity: 0, y: 8 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.25 }}
            className="space-y-1"
          >
            <h3 className="text-xl font-bold text-foreground">Account created!</h3>
            <p className="text-sm text-muted-foreground">
              Verification link sent to{' '}
              <span className="font-semibold text-foreground">{formData.email}</span>
            </p>
          </motion.div>

          <motion.div
            initial={{ opacity: 0, y: 8 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.35 }}
            className="w-full"
          >
            <Button
              onClick={() => navigate('/login')}
              className="w-full h-11 rounded-md bg-primary text-primary-foreground hover:bg-primary/90 font-semibold"
            >
              Go to Login
            </Button>
          </motion.div>
        </motion.div>
      </AuthLayout>
    );
  }

  // ── Step: details ──────────────────────────────────────────────────────────
  const purposeLabel =
    purpose === 'own_organization' ? 'Organization name' :
    purpose === 'integrate_app'   ? 'Application name' : '';

  return (
    <AuthLayout
      title={
        purpose === 'own_organization' ? 'Set up your organization' :
        purpose === 'integrate_app'   ? 'Integrate your application' :
        'Create your account'
      }
      subtitle="Fill in your details below"
      currentStep={STEP_MAP.details}
      totalSteps={3}
    >
      <AnimatePresence mode="wait">
        <motion.div
          key="details"
          initial={{ opacity: 0, y: 16 }}
          animate={{ opacity: 1, y: 0 }}
          exit={{ opacity: 0, y: -16 }}
          transition={{ duration: 0.3 }}
          className="bg-card border border-border rounded-xl shadow-sm overflow-hidden"
        >
          {/* Back header */}
          <div className="px-5 py-3.5 border-b border-border flex items-center gap-2">
            <button
              onClick={() => setStep(purpose === 'join_team' ? 'workspace' : 'purpose')}
              className="text-muted-foreground hover:text-foreground transition-colors"
            >
              <ChevronsLeft className="w-5 h-5" />
            </button>
            <span className="text-sm font-medium text-foreground">Account details</span>
          </div>

          <form onSubmit={handleSubmit} className="p-5 space-y-4">
            {/* Name */}
            <div className="grid grid-cols-2 gap-3">
              <Input
                name="first_name" type="text" required
                label="First name" labelClassName="text-xs font-medium text-foreground"
                placeholder="John"
                value={formData.first_name} onChange={handleChange}
                iconLeft={<User className="h-3.5 w-3.5 text-muted-foreground" />}
              />
              <Input
                name="last_name" type="text" required
                label="Last name" labelClassName="text-xs font-medium text-foreground"
                placeholder="Smith"
                value={formData.last_name} onChange={handleChange}
                iconLeft={<User className="h-3.5 w-3.5 text-muted-foreground" />}
              />
            </div>

            {/* Email + Organisation name — same row when purposeLabel exists */}
            <div className={purposeLabel ? 'grid grid-cols-2 gap-3' : ''}>
              <Input
                name="email" type="email" required
                label="Email address" labelClassName="text-xs font-medium text-foreground"
                placeholder="you@company.com"
                value={formData.email} onChange={handleChange}
                iconLeft={<Mail className="h-3.5 w-3.5 text-muted-foreground" />}
                error={touched.email && !validateEmail(formData.email) ? 'Enter a valid email.' : undefined}
                onBlur={() => setTouched(prev => ({ ...prev, email: true }))}
              />
              {purposeLabel && (
                <Input
                  name="workspace_name" type="text"
                  required={purpose === 'own_organization'}
                  label={purposeLabel} labelClassName="text-xs font-medium text-foreground"
                  placeholder={`Enter ${purposeLabel.toLowerCase()}`}
                  value={formData.workspace_name} onChange={handleChange}
                  iconLeft={<Building2 className="h-3.5 w-3.5 text-muted-foreground" />}
                />
              )}
            </div>

            {/* Password */}
            <div className="grid grid-cols-2 gap-3">
              <Input
                name="password"
                type={showPassword ? 'text' : 'password'}
                required
                label="Password" labelClassName="text-xs font-medium text-foreground"
                placeholder="Min. 8 chars"
                value={formData.password} onChange={handleChange}
                iconLeft={<Lock className="h-3.5 w-3.5 text-muted-foreground" />}
                iconRight={
                  <button type="button" onClick={() => setShowPassword(v => !v)}
                    className="text-muted-foreground hover:text-foreground transition-colors">
                    {showPassword ? <EyeOff className="h-3.5 w-3.5" /> : <Eye className="h-3.5 w-3.5" />}
                  </button>
                }
                error={touched.password && formData.password.length < 8 ? 'Min. 8 characters.' : undefined}
                onBlur={() => setTouched(prev => ({ ...prev, password: true }))}
              />
              <Input
                name="confirm_password"
                type={showConfirmPassword ? 'text' : 'password'}
                required
                label="Confirm" labelClassName="text-xs font-medium text-foreground"
                placeholder="Re-enter"
                value={formData.confirm_password} onChange={handleChange}
                iconLeft={<Lock className="h-3.5 w-3.5 text-muted-foreground" />}
                iconRight={
                  <button type="button" onClick={() => setShowConfirmPassword(v => !v)}
                    className="text-muted-foreground hover:text-foreground transition-colors">
                    {showConfirmPassword ? <EyeOff className="h-3.5 w-3.5" /> : <Eye className="h-3.5 w-3.5" />}
                  </button>
                }
                error={
                  touched.confirm_password && formData.password !== formData.confirm_password
                    ? "Passwords don't match." : undefined
                }
                onBlur={() => setTouched(prev => ({ ...prev, confirm_password: true }))}
              />
            </div>

            {/* Error */}
            {error && (
              <motion.div
                initial={{ opacity: 0, y: 6 }}
                animate={{ opacity: 1, y: 0 }}
                className="flex items-center gap-2 p-3 rounded-md bg-destructive/10 border border-destructive/20 text-destructive"
              >
                <AlertCircle className="w-4 h-4 flex-shrink-0" />
                <span className="text-xs">{error}</span>
              </motion.div>
            )}

            {/* Submit */}
            <Button
              type="submit" disabled={isLoading}
              className="w-full h-11 rounded-md bg-primary text-primary-foreground hover:bg-primary/90 disabled:opacity-60 font-semibold"
            >
              {isLoading ? (
                <><Loader2 className="w-4 h-4 animate-spin mr-2" />Creating account…</>
              ) : (
                purpose === 'own_organization' ? 'Create Organization' :
                purpose === 'integrate_app'   ? 'Connect Application' :
                'Create Account'
              )}
            </Button>
          </form>

          <div className="px-5 pb-5 text-center">
            <span className="text-xs text-muted-foreground">Already have an account? </span>
            <Link to="/login" className="text-xs font-semibold text-primary hover:underline">Sign in</Link>
          </div>
        </motion.div>
      </AnimatePresence>
    </AuthLayout>
  );
}
