import React, { useState, useEffect } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { 
  Mail, Lock, Loader2, User, Building2, AlertCircle, CheckCircle2, 
  Eye, EyeOff, Users, Building, Globe, ChevronsRight, ChevronsLeft  
} from 'lucide-react';
import { motion } from 'framer-motion';
import { useAuthStore } from '../../lib/auth';
import api from '../../services/api';
import { AuthLayout } from './AuthLayout';
import { Button } from '../../components/ui/button';
import { Input } from '../../components/ui/input';
import { SearchSelect } from '../../components/ui/search-select';

// Types for the signup flow
type SignupPurpose = 'own_organization' | 'join_team' | 'integrate_app' | null;

interface Workspace {
  id: string;
  name: string;
  slug: string;
}

interface WorkspaceApiResponse {
  id: string;
  name: string;
  slug: string;
  status: string;
  db_type: string;
  schema_version: number;
  created_at: string;
  updated_at: string;
}

interface CustomRole {
  id: string;
  name: string;
  description: string;
}

interface WorkspaceRoleApiResponse {
  id: string;
  name: string;
  description: string | null;
  is_system_role: boolean;
  master_role_name: string | null;
}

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
  const [selectedRole, setSelectedRole] = useState<string>('workspace_user'); // Default system role

  const [formData, setFormData] = useState({
    first_name: '',
    last_name: '',
    email: '',
    password: '',
    confirm_password: '',
    workspace_name: '',
    workspace_id: ''
  });

  // Step mapping for progress indicator
  const getStepNumber = (step: 'purpose' | 'details' | 'workspace' | 'success'): number => {
    switch (step) {
      case 'purpose': return 1;
      case 'details': return 2;
      case 'workspace': return 2; // Workspace selection is part of step 2
      case 'success': return 3;
      default: return 1;
    }
  };

  const getTotalSteps = (): number => {
    // All flows have 3 main steps: purpose -> details/workspace -> success
    return 3;
  };

  const [error, setError] = useState('');
  const [touched, setTouched] = useState<Record<string, boolean>>({});

  // Fetch workspaces for join team option
  useEffect(() => {
    if (purpose === 'join_team') {
      fetchWorkspaces();
    }
  }, [purpose]);

  const fetchWorkspaces = async () => {
    try {
      const response = await api.get<WorkspaceApiResponse[]>('/workspaces/public');
      const data = response.data;

      // Transform API response to match our Workspace interface
      const workspaceData: Workspace[] = data.map((ws) => ({
        id: ws.id,
        name: ws.name,
        slug: ws.slug
      }));

      setWorkspaces(workspaceData);
    } catch (err) {
      console.error('Failed to fetch workspaces:', err);
      setError('Unable to load available workspaces. Please try again.');
    }
  };

  const fetchCustomRoles = async () => {
    if (!selectedWorkspace) return;

    try {
      const response = await api.get<WorkspaceRoleApiResponse[]>(`/roles/public/workspace/${selectedWorkspace.id}`);
      const data = response.data;
      
      // Transform API response to match our CustomRole interface
      // Filter out system roles and only show custom roles
      const customRoleData: CustomRole[] = data
        .filter((role) => !role.is_system_role)
        .map((role) => ({
          id: role.id,
          name: role.name,
          description: role.description || ''
        }));
      
      setCustomRoles(customRoleData);
    } catch (err) {
      console.error('Failed to fetch custom roles:', err);
      setError('Unable to load workspace roles. Please try again.');
    }
  };

  const validateEmail = (email: string) => {
    return String(email)
      .toLowerCase()
      .match(
        /^(([^<>()[\]\\.,;:\s@"]+(\.[^<>()[\]\\.,;:\s@"]+)*)|(".+"))@((\[[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}\])|(([a-zA-Z\-0-9]+\.)+[a-zA-Z]{2,}))$/
      );
  };

  const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) => {
    const { name, value } = e.target;
    setFormData(prev => ({ ...prev, [name]: value }));
    setTouched(prev => ({ ...prev, [name]: true }));
    if (error) setError('');

    // Fetch custom roles when workspace is selected
    if (name === 'workspace_id' && value) {
      fetchCustomRoles();
    }
  };

  const handleWorkspaceSelect = (workspace: Workspace) => {
    setSelectedWorkspace(workspace);
    setFormData(prev => ({ 
      ...prev, 
      workspace_id: workspace.id,
      workspace_name: workspace.name
    }));
    fetchCustomRoles();
  };

  const handlePurposeSelect = (selectedPurpose: SignupPurpose) => {
    setPurpose(selectedPurpose);
    if (selectedPurpose === 'own_organization') {
      setStep('details');
      setSelectedRole('workspace_admin');
    } else if (selectedPurpose === 'join_team') {
      setStep('workspace');
      setSelectedRole('workspace_user');
    } else if (selectedPurpose === 'integrate_app') {
      setStep('details');
      setSelectedRole('consumer_admin');
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');

    // Validation
    if (!validateEmail(formData.email)) {
      setError('Please enter a valid business email address');
      return;
    }

    if (formData.password.length < 8) {
      setError('Password must be at least 8 characters long');
      return;
    }

    if (formData.password !== formData.confirm_password) {
      setError('Passwords do not match. Please verify your entries.');
      return;
    }

    if (purpose === 'join_team' && !selectedWorkspace) {
      setError('Please select a workspace to join');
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
          .replace(/[^a-z0-9-]/g, ''),
        role_id: selectedRole, // Pass workspace role ID
        workspace_id: formData.workspace_id || undefined // Optional for joining existing workspaces
      };

      await customSignup(signupData);
      setStep('success');
    } catch (err) {
      setError((err as Error).message || 'Signup failed. This email might already be registered.');
    }
  };

  // Purpose Selection Step
  if (step === 'purpose') {
  return (
    <AuthLayout
      title="Welcome to Agentic Workflow Builder"
      subtitle="Let's get started with your journey"
      currentStep={getStepNumber(step)}
      totalSteps={getTotalSteps()}
    >
      <div className="space-y-5">
        <motion.div
          initial={{ opacity: 0, y: 15 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1 }}
          className="text-center"
        >
          <p className="text-gray-600 font-normal text-sm leading-relaxed max-w-md mx-auto">
            What brings you here today? Help us set up your account properly.
          </p>
        </motion.div>

        <div className="space-y-4">
          {/* Run Organization */}
          <motion.div
            initial={{ opacity: 0, x: -15 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: 0.2 }}
            onClick={() => handlePurposeSelect('own_organization')}
            className="
              group w-full p-4 rounded-xl cursor-pointer
              bg-white border border-gray-200
              hover:bg-gray-50 hover:border-blue-300
              shadow-sm hover:shadow-md
              transition-all duration-300
              relative overflow-hidden
            "
          >
            <div className="flex flex-col sm:flex-row items-start gap-3">
              <div className="relative flex-shrink-0">
                <div className="w-10 h-10 rounded-lg bg-blue-50 flex items-center justify-center group-hover:bg-blue-100 transition-colors">
                  <Building className="w-5 h-5 text-blue-600 group-hover:text-blue-700 transition-colors" />
                </div>
                <motion.div 
                  className="absolute inset-0 bg-blue-100 rounded-lg opacity-0 group-hover:opacity-100 transition-opacity"
                  initial={false}
                  animate={{ scale: 0 }}
                  whileHover={{ scale: 1 }}
                />
              </div>

              <div className="flex-1 pt-0.5">
                <h3 className="font-semibold text-gray-900 text-base mb-1">
                  Run my organization
                </h3>
                <p className="text-xs text-gray-600 leading-relaxed">
                  Set up your own workspace and manage your team. Perfect for business owners and team leaders.
                </p>
              </div>
              
              <div className="flex items-center justify-center w-7 h-7 rounded-full bg-gray-100 group-hover:bg-blue-50 transition-colors mt-2 sm:mt-0">
                <ChevronsRight
                  className="
                    w-4 h-4
                    text-gray-400
                    group-hover:text-blue-600
                    transition-colors
                  "
                />
              </div>
            </div>
          </motion.div>

          {/* Join Team */}
          <motion.div
            initial={{ opacity: 0, x: -15 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: 0.3 }}
            onClick={() => handlePurposeSelect('join_team')}
            className="
              group w-full p-4 rounded-xl cursor-pointer
              bg-white border border-gray-200
              hover:bg-gray-50 hover:border-blue-300
              shadow-sm hover:shadow-md
              transition-all duration-300
              relative overflow-hidden
            "
          >
            <div className="flex flex-col sm:flex-row items-start gap-3">
              <div className="relative flex-shrink-0">
                <div className="w-10 h-10 rounded-lg bg-blue-50 flex items-center justify-center group-hover:bg-blue-100 transition-colors">
                  <Users className="w-5 h-5 text-blue-600 group-hover:text-blue-700 transition-colors" />
                </div>
                <motion.div 
                  className="absolute inset-0 bg-blue-100 rounded-lg opacity-0 group-hover:opacity-100 transition-opacity"
                  initial={false}
                  animate={{ scale: 0 }}
                  whileHover={{ scale: 1 }}
                />
              </div>

              <div className="flex-1 pt-0.5">
                <h3 className="font-semibold text-gray-900 text-base mb-1">
                  Join my team
                </h3>
                <p className="text-xs text-gray-600 leading-relaxed">
                  Become part of an existing organization. You'll need to select which team to join.
                </p>
              </div>
              
              <div className="flex items-center justify-center w-7 h-7 rounded-full bg-gray-100 group-hover:bg-blue-50 transition-colors mt-2 sm:mt-0">
                <ChevronsRight
                  className="
                    w-4 h-4
                    text-gray-400
                    group-hover:text-blue-600
                    transition-colors
                  "
                />
              </div>
            </div>
          </motion.div>

          {/* Integrate App */}
          <motion.div
            initial={{ opacity: 0, x: -15 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: 0.4 }}
            onClick={() => handlePurposeSelect("integrate_app")}
            className="
              group w-full p-4 rounded-xl cursor-pointer
              bg-white border border-gray-200
              hover:bg-gray-50 hover:border-blue-300
              shadow-sm hover:shadow-md
              transition-all duration-300
              relative overflow-hidden
            "
          >
            <div className="flex flex-col sm:flex-row items-start gap-3">
              <div className="relative flex-shrink-0">
                <div className="w-10 h-10 rounded-lg bg-blue-50 flex items-center justify-center group-hover:bg-blue-100 transition-colors">
                  <Globe className="w-5 h-5 text-blue-600 group-hover:text-blue-700 transition-colors" />
                </div>
                <motion.div 
                  className="absolute inset-0 bg-blue-100 rounded-lg opacity-0 group-hover:opacity-100 transition-opacity"
                  initial={false}
                  animate={{ scale: 0 }}
                  whileHover={{ scale: 1 }}
                />
              </div>

              <div className="flex-1 pt-0.5">
                <h3 className="font-semibold text-gray-900 text-base mb-1">
                  Integrate with my application
                </h3>
                <p className="text-xs text-gray-600 leading-relaxed">
                  Connect Agentic Workflow Builder to your existing application or service.
                </p>
              </div>
              
              <div className="flex items-center justify-center w-7 h-7 rounded-full bg-gray-100 group-hover:bg-blue-50 transition-colors mt-2 sm:mt-0">
                <ChevronsRight
                  className="
                    w-4 h-4
                    text-gray-400
                    group-hover:text-blue-600
                    transition-colors
                  "
                />
              </div>
            </div>
          </motion.div>
        </div>

        <motion.div 
          className="flex flex-col items-center gap-3 pt-4"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.5 }}
        >
          <div className="flex items-center gap-2 text-sm">
            <span className="text-gray-600">
              Already have an account?
            </span>
            <Link
              to="/login"
              className="
                text-blue-600 font-semibold
                hover:text-blue-700
                transition-colors
              "
            >
              Sign in
            </Link>
          </div>
        </motion.div>
      </div>
    </AuthLayout>
  );
}

  if (step === 'workspace') {
    return (
      <AuthLayout
        title="Join an Existing Team"
        subtitle="Select the organization you want to join"
        currentStep={getStepNumber(step)}
        totalSteps={getTotalSteps()}
      >
        <motion.div 
          className="flex flex-col gap-8"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.3 }}
        >
          <motion.div
            initial={{ opacity: 0, x: -10 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.3, delay: 0.1 }}
          >
            <Button
              variant="ghost"
              onClick={() => setStep('purpose')}
              className="text-primary hover:text-primary/80 font-medium p-0 h-auto -ml-2 text-base"
            >
              <ChevronsLeft className="w-6 h-6 mr-1" />
              Back to purpose selection
            </Button>
          </motion.div>

          <motion.div 
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.3, delay: 0.2 }}
            className="bg-card border border-border/50 rounded-2xl p-6"
          >
            <h3 className="font-semibold text-foreground text-lg mb-4 flex items-center gap-2">
              <Building className="w-5 h-5 text-primary" />
              Available Workspaces
            </h3>
            <SearchSelect
              options={workspaces.map(w => ({ value: w.id, label: w.name, icon: <Building className="w-4 h-4" /> }))}
              value={selectedWorkspace?.id}
              onChange={(value) => {
                const workspace = workspaces.find(w => w.id === value);
                if (workspace) {
                  handleWorkspaceSelect(workspace);
                }
              }}
              placeholder="Search and select a workspace..."
              searchable={true}
            />
          </motion.div>

          {selectedWorkspace && (
            <motion.div 
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.3, delay: 0.3 }}
              className="bg-card border border-border/50 rounded-2xl p-6"
            >
              <h3 className="font-semibold text-foreground text-lg mb-4 flex items-center gap-2">
                <Users className="w-5 h-5 text-primary" />
                Select Your Role
              </h3>
              <SearchSelect
                options={[
                  { value: 'workspace_user', label: 'Team Member', description: 'Standard user permissions' },
                  ...customRoles.map(r => ({ value: r.id, label: r.name, description: r.description }))
                ].map(r => ({ value: r.value, label: r.description ? `${r.label} - ${r.description}` : r.label }))}
                value={selectedRole}
                onChange={setSelectedRole}
                placeholder="Search and select a role..."
                searchable={true}
              />
            </motion.div>
          )}

          <motion.div
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.3, delay: 0.4 }}
          >
            <Button
              onClick={() => setStep('details')}
              disabled={!selectedWorkspace}
              className="w-full bg-primary text-primary-foreground hover:bg-primary/90 py-6 text-base font-semibold rounded-xl"
            >
              Continue to Account Details
            </Button>
          </motion.div>
        </motion.div>
      </AuthLayout>
    );
  }

  if (step === 'success') {
    return (
      <AuthLayout
        title="Verify your email"
        subtitle="We've sent a verification link to your inbox"
        currentStep={getStepNumber(step)}
        totalSteps={getTotalSteps()}
      >
        <motion.div 
          className="flex flex-col items-center text-center gap-8 py-8"
          initial={{ opacity: 0, scale: 0.95 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ duration: 0.3 }}
        >
          <motion.div 
            className="relative"
            initial={{ scale: 0 }}
            animate={{ scale: 1 }}
            transition={{ 
              type: "spring", 
              stiffness: 200, 
              damping: 15,
              delay: 0.1
            }}
          >
            <div className="w-24 h-24 bg-green-500 text-white rounded-full flex items-center justify-center mx-auto">
              <CheckCircle2 className="w-12 h-12" />
            </div>
            <div className="absolute inset-0 w-24 h-24 bg-green-500/20 rounded-full animate-ping"></div>
          </motion.div>
          
          <motion.div 
            className="space-y-4 max-w-md"
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.2 }}
          >
            <h3 className="text-2xl font-bold text-foreground">
              Account Created Successfully!
            </h3>
            <p className="text-foreground font-medium">
              We've sent a verification link to <strong className="text-primary">{formData.email}</strong>
            </p>
            <p className="text-muted-foreground">
              Please check your email and click the verification link to activate your account.
            </p>
          </motion.div>
          
          <motion.div
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.3 }}
          >
            <Button 
              variant="default" 
              className="bg-primary text-primary-foreground hover:bg-primary/90 py-6 px-8 text-base font-semibold rounded-xl" 
              onClick={() => navigate('/login')}
            >
              Go to Login
            </Button>
          </motion.div>
        </motion.div>
      </AuthLayout>
    );
  }

  return (
    <AuthLayout
      title={purpose === 'own_organization' ? "Set up your organization" : 
             purpose === 'integrate_app' ? "Integrate your application" : 
             "Create your account"}
      subtitle="Tell us about yourself"
    >
      <motion.div 
        className="flex flex-col gap-5"
        initial={{ opacity: 0, y: 15 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.3 }}
      >
        {purpose && (
          <motion.div
            initial={{ opacity: 0, x: -10 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.3, delay: 0.1 }}
          >
            <Button
              variant="ghost"
              onClick={() => setStep('purpose')}
              className="text-blue-600 hover:text-blue-700 font-medium p-0 h-auto -ml-2 text-sm"
            >
              <ChevronsLeft className="w-6 h-6 mr-1" />
              Change purpose
            </Button>
          </motion.div>
        )}

        <motion.form 
          onSubmit={handleSubmit} 
          className="space-y-4"
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.3, delay: 0.2 }}
        >
          {/* Name Section */}
          <motion.div
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.3 }}
            className="bg-white border border-gray-200 rounded-xl p-4"
          >
            <h3 className="font-semibold text-gray-900 text-base mb-3 flex items-center gap-1.5">
              <User className="w-4 h-4 text-blue-600" />
              Personal Information
            </h3>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              <Input
                name="first_name"
                type="text"
                required
                label="First Name"
                labelClassName="text-xs font-medium text-gray-700"
                placeholder="Enter your first name"
                value={formData.first_name}
                onChange={handleChange}
                iconLeft={<User className="h-3.5 w-3.5" />}
              />
              <Input
                name="last_name"
                type="text"
                required
                label="Last Name"
                labelClassName="text-xs font-medium text-gray-700"
                placeholder="Enter your last name"
                value={formData.last_name}
                onChange={handleChange}
                iconLeft={<User className="h-3.5 w-3.5" />}
              />
            </div>
          </motion.div>

          {/* Email Section */}
          <motion.div
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.4 }}
            className="bg-white border border-gray-200 rounded-xl p-4"
          >
            <h3 className="font-semibold text-gray-900 text-base mb-3 flex items-center gap-1.5">
              <Mail className="w-4 h-4 text-blue-600" />
              Account Details
            </h3>
            <Input
              name="email"
              type="email"
              required
              label="Email Address"
              labelClassName="text-xs font-medium text-gray-700"
              placeholder="Enter your email address"
              value={formData.email}
              onChange={handleChange}
              iconLeft={<Mail className="h-3.5 w-3.5" />}
              error={touched.email && !validateEmail(formData.email) ? 'Please enter a valid email address.' : undefined}
              onBlur={() => setTouched(prev => ({ ...prev, email: true }))}
            />
          </motion.div>

          {/* Workspace Section */}
          {(purpose === 'own_organization' || purpose === 'integrate_app') && (
            <motion.div
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.5 }}
              className="bg-white border border-gray-200 rounded-xl p-4"
            >
              <h3 className="font-semibold text-gray-900 text-base mb-3 flex items-center gap-1.5">
                <Building2 className="w-4 h-4 text-blue-600" />
                {purpose === 'own_organization' ? 'Organization' : 'Application'} Details
              </h3>
              <Input
                name="workspace_name"
                type="text"
                required={purpose === 'own_organization'}
                label={purpose === 'own_organization' ? 'Organization Name' : 'Application Name'}
                labelClassName="text-xs font-medium text-gray-700"
                placeholder={purpose === 'own_organization' ? 'Enter your organization name' : 'Enter your application name'}
                value={formData.workspace_name}
                onChange={handleChange}
                iconLeft={<Building2 className="h-3.5 w-3.5" />}
              />
            </motion.div>
          )}

          {/* Password Section */}
          <motion.div
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.6 }}
            className="bg-white border border-gray-200 rounded-xl p-4"
          >
            <h3 className="font-semibold text-gray-900 text-base mb-3 flex items-center gap-1.5">
              <Lock className="w-4 h-4 text-blue-600" />
              Security
            </h3>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              <div className="relative">
                <Input
                  name="password"
                  type={showPassword ? "text" : "password"}
                  required
                  label="Password"
                  labelClassName="text-xs font-medium text-gray-700"
                  placeholder="Create a strong password"
                  value={formData.password}
                  onChange={handleChange}
                  iconLeft={<Lock className="h-3.5 w-3.5" />}
                  iconRight={showPassword ? <EyeOff onClick={() => setShowPassword(!showPassword)} className="h-3.5 w-3.5" /> : <Eye onClick={() => setShowPassword(!showPassword)} className="h-3.5 w-3.5" />}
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
                  labelClassName="text-xs font-medium text-gray-700"
                  placeholder="Confirm your password"
                  value={formData.confirm_password}
                  onChange={handleChange}
                  iconLeft={<Lock className="h-3.5 w-3.5" />}
                  iconRight={showConfirmPassword ? <EyeOff onClick={() => setShowConfirmPassword(!showConfirmPassword)} className="h-3.5 w-3.5" /> : <Eye onClick={() => setShowConfirmPassword(!showConfirmPassword)} className="h-3.5 w-3.5" />}
                  error={touched.confirm_password && formData.password !== formData.confirm_password ? 'Passwords do not match. Please verify your entries.' : undefined}
                  onBlur={() => setTouched(prev => ({ ...prev, confirm_password: true }))}
                />
              </div>
            </div>
          </motion.div>

          {/* Error Message */}
          {error && (
            <motion.div
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              className="p-3 bg-red-50 border border-red-200 text-red-700 rounded-xl flex items-center gap-2"
            >
              <AlertCircle className="w-4 h-4 flex-shrink-0" />
              <span className="text-xs">{error}</span>
            </motion.div>
          )}

          {/* Submit Button */}
          <motion.div
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.7 }}
            className="pt-1"
          >
            <Button
              type="submit"
              disabled={isLoading}
              className="w-full bg-blue-600 text-white hover:bg-blue-700 py-3 text-sm font-semibold rounded-xl"
            >
              {isLoading ? (
                <>
                  <Loader2 className="w-4 h-4 animate-spin mr-2" />
                  Creating Account...
                </>
              ) : (
                purpose === 'own_organization' ? 'Create Organization' :
                purpose === 'integrate_app' ? 'Integrate Application' :
                'Create Account'
              )}
            </Button>
          </motion.div>
        </motion.form>
      </motion.div>
    </AuthLayout>
  );
}