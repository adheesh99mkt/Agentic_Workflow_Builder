import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { 
  Mail, Lock, Loader2, User, Building2, AlertCircle, CheckCircle2, 
  Eye, EyeOff, Users, Building, Globe, ChevronsRight, ChevronsLeft  
} from 'lucide-react';
import { useAuthStore } from '../../lib/auth';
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
      const response = await fetch('/api/v1/administration/workspaces/public');
      if (!response.ok) {
        throw new Error('Failed to fetch workspaces');
      }
      const data: WorkspaceApiResponse[] = await response.json();
      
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
      const response = await fetch(`/api/v1/administration/roles/public/workspace/${selectedWorkspace.id}`);
      if (!response.ok) {
        throw new Error('Failed to fetch workspace roles');
      }
      const data: WorkspaceRoleApiResponse[] = await response.json();
      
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
      >
        <div className="space-y-3">
          <div className="text-center">
            <p className="text-primary font-normal mb-5 text-xs leading-relaxed opacity-75">
              What brings you here today? Help us set up your account properly.
            </p>
          </div>

        <div className="grid gap-2">
           
        <div onClick={() => handlePurposeSelect('own_organization')}
              className="group w-full p-3 rounded-md text-left transition-all cursor-pointer 
              shadow-md border border-primary/10 flex items-center justify-center"
            >
                <div className="flex items-start gap-3 w-full">
                    <div className="w-10 h-10 rounded-md bg-primary/80 flex items-center justify-center 
                        flex-shrink-0 transition-colors
                        group-hover:bg-primary group-hover:text-primary-foreground ">
                        <Building className="w-4 h-4 text-primary-foreground  rounded-md transition-colors group-hover:text-white group-hover:bg-primary-foreground" />
                    </div>                   
                    <div className="flex-1">
                        <h3 className="font-semibold text-primary mb-2 transition-colors">
Run my organization                        </h3>
                        <p className="text-xs text-muted-foreground">
                    Set up your own workspace and manage your team. Perfect for business owners and team leaders.
                        </p>
                    </div>
                    <ChevronsRight className="w-5 h-5 text-muted-foreground transition-colors group-hover:text-primary" />
                </div>
            </div>
        
            <div onClick={() => handlePurposeSelect('join_team')}
              className="group w-full p-3 rounded-md text-left transition-all cursor-pointer 
              hover:bg-blue-100 shadow-md flex items-center justify-center"
            >
                <div className="flex items-start gap-3 w-full">
                    <div className="w-11 h-11 rounded-md bg-accent flex items-center justify-center 
                        flex-shrink-0 transition-colors
                        group-hover:bg-blue-200 group-hover:text-blue-500">
                        <Users className="w-5 h-5 transition-colors group-hover:text-white group-hover:bg-blue-500" />
                    </div>                   
                    <div className="flex-1">
                        <h3 className="font-semibold text-primary/80 mb-2 transition-colors group-hover:text-blue-500">
                            Join my team
                        </h3>
                        <p className="text-xs text-muted-foreground">
                    Become part of an existing organization. You'll need to select which team to join.
                        </p>
                    </div>
                    <ChevronsRight className="w-5 h-5 text-muted-foreground transition-colors group-hover:text-blue-500" />
                </div>
            </div>

            
            <div onClick={() => handlePurposeSelect("integrate_app")}
              className="group w-full p-5 rounded-md text-left transition-all cursor-pointer 
              hover:bg-blue-100 shadow-md flex items-center justify-center"
            >
                <div className="flex items-start gap-3 w-full">
                    <div className="w-11 h-11 rounded-md bg-accent flex items-center justify-center 
                        flex-shrink-0 transition-colors
                        group-hover:bg-blue-200 group-hover:text-blue-500">
                        <Globe className="w-5 h-5 transition-colors group-hover:text-white group-hover:bg-blue-500" />
                    </div>
                    <div className="flex-1">
                        <h3 className="font-semibold text-primary/80 mb-2 transition-colors group-hover:text-blue-500">
                            Integrate with my application
                        </h3>
                        <p className="text-xs text-muted-foreground">
                            Connect Agentic Workflow Builder to your existing application or service.
                        </p>
                    </div>
                    <ChevronsRight className="w-5 h-5 text-muted-foreground transition-colors group-hover:text-blue-500" />
                </div>
            </div>
        </div>

          <div className="text-center text-sm pt-4">
            <span className="text-muted-foreground">Already have an account? </span>
            <Button
              variant="link"
              onClick={() => navigate('/login')}
              className="text-primary text-balance hover:text-blue-500 font-semibold p-0 h-auto"
            >
                Sign in
            </Button>
          </div>
        </div>

      </AuthLayout>
    );
  }

  if (step === 'workspace') {
    return (
      <AuthLayout
        title="Join an Existing Team"
        subtitle="Select the organization you want to join"
      >
        <div className="space-y-6">
          <Button
            variant="link"
            onClick={() => setStep('purpose')}
              className="text-primary text-balance hover:text-pretty font-semibold p-0 h-auto justify-center w-full"
            >
            <ChevronsLeft  className="w-5 h-5 group-hover:text-primary text-primary transition-colors" />
            Back to purpose selection
          </Button>

          <div className="space-y-4">
            <h3 className="font-medium">Available Workspaces</h3>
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
          </div>

          {selectedWorkspace && (
            <div className="space-y-4">
              <h3 className="font-medium">Select Your Role</h3>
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
            </div>
          )}

          <Button
            onClick={() => setStep('details')}
            disabled={!selectedWorkspace}
            className="w-full"
          >
            Continue to Account Details
          </Button>
        </div>
      </AuthLayout>
    );
  }

  if (step === 'success') {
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
      title={purpose === 'own_organization' ? "Set up your organization" : 
             purpose === 'integrate_app' ? "Integrate your application" : 
             "Create your account"}
      subtitle="Tell us about yourself"
    >
      <div className="space-y-6">
        {purpose && (
          <Button
            variant="link"
            onClick={() => setStep('purpose')}
              className="text-primary text-balance hover:text-blue-500 font-semibold p-0 h-auto"
          >
            <ChevronsLeft  className="w-5 h-5 text-muted-foreground group-hover:text-blue-500 transition-colors" />
            Change purpose
          </Button>
        )}

        <form onSubmit={handleSubmit} className="space-y-4">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <Input
              name="first_name"
              type="text"
              required
              label="First Name"
              labelClassName="text-xs font-semibold tracking-wider"
              placeholder="Enter your first name"
              value={formData.first_name}
              onChange={handleChange}
              iconLeft={<User className="h-4 w-4" />}
            />
            <Input
              name="last_name"
              type="text"
              required
              label="Last Name"
              labelClassName="text-xs font-semibold tracking-wider"
              placeholder="Enter your last name"
              value={formData.last_name}
              onChange={handleChange}
              iconLeft={<User className="h-4 w-4" />}
            />
          </div>

          <Input
            name="email"
            type="email"
            required
            label="Email"
            labelClassName="text-xs font-semibold tracking-wider"
            placeholder="Enter your email address"
            value={formData.email}
            onChange={handleChange}
            iconLeft={<Mail className="h-4 w-4" />}
            error={touched.email && !validateEmail(formData.email) ? 'Please enter a valid email address.' : undefined}
            onBlur={() => setTouched(prev => ({ ...prev, email: true }))}
          />

          {(purpose === 'own_organization' || purpose === 'integrate_app') && (
            <Input
              name="workspace_name"
              type="text"
              required={purpose === 'own_organization'}
              label={purpose === 'own_organization' ? 'Organization Name' : 'Application Name'}
              labelClassName="text-sm font-normal tracking-wider"
              placeholder={purpose === 'own_organization' ? 'Enter your organization name' : 'Enter your application name'}
              value={formData.workspace_name}
              onChange={handleChange}
              iconLeft={<Building2 className="h-4 w-4" />}
            />
          )}

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div className="relative">
              <Input
                name="password"
                type={showPassword ? "text" : "password"}
                required
                label="Password"
                labelClassName="text-sm font-normal tracking-wider"   
                placeholder="••••••••"
                value={formData.password}
                onChange={handleChange}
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
                labelClassName="text-sm font-normal tracking-wider"
                placeholder="••••••••"
                value={formData.confirm_password}
                onChange={handleChange}
                iconLeft={<Lock className="h-4 w-4" />}
                iconRight={showConfirmPassword ? <EyeOff onClick={() => setShowConfirmPassword(!showConfirmPassword)} className="h-4 w-4" /> : <Eye onClick={() => setShowConfirmPassword(!showConfirmPassword)} className="h-4 w-4" />}
                error={touched.confirm_password && formData.password !== formData.confirm_password ? 'Passwords do not match. Please verify your entries.' : undefined}
                onBlur={() => setTouched(prev => ({ ...prev, confirm_password: true }))}
              />
            </div>
          </div>

          {error && (
            <div className="p-3 bg-red-50 border border-red-100 text-red-600 text-xs rounded-md flex items-center gap-2">
              <AlertCircle className="w-4 h-4 flex-shrink-0" />
              {error}
            </div>
          )}

          <Button
            type="submit"
            disabled={isLoading}
            className="w-full bg-accent-foreground text-accent font-normal hover:bg-accent hover:text-accent-foreground hover:border border-accent-foreground transition-colors"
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
        </form>
      </div>
    </AuthLayout>
  );
}