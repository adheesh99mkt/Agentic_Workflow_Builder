import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { 
  Mail, Lock, Loader2, User, Shield, AlertCircle, CheckCircle2, 
  Eye, EyeOff, Key, Timer, X
} from 'lucide-react';
import { useAuthStore } from '../../lib/auth';
import { AuthLayout } from './AuthLayout';
import { Button } from '../../components/ui/button';
import { Input } from '../../components/ui/input';

// Security questions for platform admin verification
const SECURITY_QUESTIONS = [
  {
    id: 'admin_secret',
    question: "What is the platform administrator's secret key?",
    hint: "This is a special key known only to authorized platform administrators"
  },
  {
    id: 'company_domain',
    question: "What is the official company domain?",
    hint: "The primary domain used for company communications"
  },
  {
    id: 'admin_email',
    question: "What is the platform administrator's official email?",
    hint: "The verified email address of the main administrator"
  }
];

// Verification codes (in a real app, these would be stored securely)
const VERIFICATION_CODES = {
  admin_secret: 'SGS-PLATFORM-2024',
  company_domain: 'sgstechsolutions.com',
  admin_email: 'sgsadmin@sgstechsolutions.com'
};

export function PlatformAdminSignup() {
  const navigate = useNavigate();
  const { customSignup, isLoading } = useAuthStore();
  const [step, setStep] = useState<'verification' | 'security' | 'details' | 'success'>('verification');
  const [verificationCode, setVerificationCode] = useState('');
  const [securityAnswers, setSecurityAnswers] = useState<Record<string, string>>({});
  const [showPassword, setShowPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState(false);
  const [timer, setTimer] = useState(300); // 5 minutes
  const [verificationError, setVerificationError] = useState('');
  const [securityError, setSecurityError] = useState('');

  const [formData, setFormData] = useState({
    first_name: '',
    last_name: '',
    email: '',
    password: '',
    confirm_password: '',
    workspace_name: 'Platform Administration',
    workspace_slug: 'platform-admin'
  });

  // Timer effect
  useEffect(() => {
    if (step === 'verification' && timer > 0) {
      const interval = setInterval(() => {
        setTimer(prev => prev - 1);
      }, 1000);
      return () => clearInterval(interval);
    } else if (timer === 0) {
      navigate('/signup'); // Redirect back to regular signup if time expires
    }
  }, [step, timer, navigate]);

  // Format time for display
  const formatTime = (seconds: number) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins}:${secs.toString().padStart(2, '0')}`;
  };

  // Verification step - check access code
  const handleVerification = () => {
    setVerificationError('');
    
    // Check if verification code matches (simplified for demo)
    if (verificationCode === 'PLATFORM-ADMIN-ACCESS') {
      setStep('security');
    } else {
      setVerificationError('Invalid verification code. Please contact system administrator.');
    }
  };

  // Security questions step
  const handleSecurityVerification = () => {
    setSecurityError('');
    
    let allCorrect = true;
    for (const [key, expectedAnswer] of Object.entries(VERIFICATION_CODES)) {
      if (securityAnswers[key]?.toLowerCase().trim() !== expectedAnswer.toLowerCase()) {
        allCorrect = false;
        break;
      }
    }
    
    if (allCorrect) {
      setStep('details');
    } else {
      setSecurityError('One or more security answers are incorrect. Please verify your information.');
    }
  };

  const handleSecurityAnswerChange = (questionId: string, value: string) => {
    setSecurityAnswers(prev => ({
      ...prev,
      [questionId]: value
    }));
    if (securityError) setSecurityError('');
  };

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
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    // Validation
    if (!validateEmail(formData.email)) {
      alert('Please enter a valid business email address');
      return;
    }

    if (formData.password.length < 12) {
      alert('Platform admin password must be at least 12 characters long');
      return;
    }

    if (formData.password !== formData.confirm_password) {
      alert('Passwords do not match');
      return;
    }

    try {
      const signupData = {
        first_name: formData.first_name,
        last_name: formData.last_name,
        email: formData.email,
        password: formData.password,
        workspace_name: formData.workspace_name,
        workspace_slug: formData.workspace_slug,
        role: 'platform_admin'
      };

      await customSignup(signupData);
      setStep('success');
    } catch (err) {
      alert('Signup failed. This email might already be registered.');
    }
  };

  // Verification Code Step
  if (step === 'verification') {
    return (
      <AuthLayout
        title="Platform Administrator Access"
        subtitle="Special administrative access verification required"
      >
        <div className="space-y-6">
          <div className="bg-yellow-50 border border-yellow-200 rounded-xl p-4">
            <div className="flex items-start gap-3">
              <Shield className="w-5 h-5 text-yellow-600 flex-shrink-0 mt-0.5" />
              <div>
                <h3 className="font-semibold text-yellow-800 mb-1">Administrative Access Required</h3>
                <p className="text-sm text-yellow-700">
                  This signup process is restricted to authorized platform administrators only. 
                  You must have received a special verification code to proceed.
                </p>
              </div>
            </div>
          </div>

          <div className="text-center">
            <div className="inline-flex items-center gap-2 px-3 py-1 bg-red-100 text-red-700 text-xs font-semibold rounded-full mb-4">
              <Timer className="w-3 h-3" />
              Time remaining: {formatTime(timer)}
            </div>
          </div>

          <div className="space-y-4">
            <div className="space-y-2">
              <label className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">
                Verification Code
              </label>
              <div className="relative">
                <Key className="absolute left-3 top-3 h-4 w-4 text-muted-foreground" />
                <Input
                  type="text"
                  value={verificationCode}
                  onChange={(e) => setVerificationCode(e.target.value)}
                  className="pl-9 font-mono"
                  placeholder="Enter verification code"
                  onKeyPress={(e) => e.key === 'Enter' && handleVerification()}
                />
              </div>
              <p className="text-xs text-muted-foreground">
                Enter the special verification code provided by your system administrator
              </p>
            </div>

            {verificationError && (
              <div className="p-3 bg-red-50 border border-red-100 text-red-600 text-xs rounded-xl flex items-center gap-2">
                <AlertCircle className="w-4 h-4 flex-shrink-0" />
                {verificationError}
              </div>
            )}

            <Button
              onClick={handleVerification}
              disabled={!verificationCode || isLoading}
              className="w-full"
            >
              {isLoading ? (
                <>
                  <Loader2 className="w-4 h-4 animate-spin mr-2" />
                  Verifying...
                </>
              ) : (
                'Verify Access'
              )}
            </Button>
          </div>

          <div className="text-center text-sm pt-4">
            <button
              onClick={() => navigate('/signup')}
              className="text-primary hover:underline font-medium"
            >
              Return to regular signup
            </button>
          </div>
        </div>
      </AuthLayout>
    );
  }

  // Security Questions Step
  if (step === 'security') {
    return (
      <AuthLayout
        title="Security Verification"
        subtitle="Please answer the following security questions"
      >
        <div className="space-y-6">
          <button
            onClick={() => setStep('verification')}
            className="flex items-center gap-2 text-muted-foreground hover:text-primary transition-colors"
          >
            <X className="w-4 h-4" />
            Back to verification
          </button>

          <div className="bg-blue-50 border border-blue-200 rounded-xl p-4">
            <div className="flex items-start gap-3">
              <Shield className="w-5 h-5 text-blue-600 flex-shrink-0 mt-0.5" />
              <div>
                <h3 className="font-semibold text-blue-800 mb-1">Additional Security Required</h3>
                <p className="text-sm text-blue-700">
                  As a platform administrator, you must verify your identity through additional security questions.
                </p>
              </div>
            </div>
          </div>

          <div className="space-y-6">
            {SECURITY_QUESTIONS.map((question) => (
              <div key={question.id} className="space-y-2">
                <label className="text-sm font-medium">
                  {question.question}
                </label>
                <Input
                  type="text"
                  value={securityAnswers[question.id] || ''}
                  onChange={(e) => handleSecurityAnswerChange(question.id, e.target.value)}
                  placeholder={question.hint}
                  className="font-mono text-sm"
                />
              </div>
            ))}

            {securityError && (
              <div className="p-3 bg-red-50 border border-red-100 text-red-600 text-xs rounded-xl flex items-center gap-2">
                <AlertCircle className="w-4 h-4 flex-shrink-0" />
                {securityError}
              </div>
            )}

            <Button
              onClick={handleSecurityVerification}
              disabled={Object.keys(securityAnswers).length < SECURITY_QUESTIONS.length}
              className="w-full"
            >
              Continue to Account Setup
            </Button>
          </div>
        </div>
      </AuthLayout>
    );
  }

  // Success Step
  if (step === 'success') {
    return (
      <AuthLayout
        title="Platform Admin Account Created"
        subtitle="Your administrative account is ready"
      >
        <div className="text-center space-y-6 py-4">
          <div className="w-16 h-16 bg-green-100 text-green-600 rounded-full flex items-center justify-center mx-auto">
            <CheckCircle2 className="w-10 h-10" />
          </div>
          <div className="space-y-2">
            <p className="text-muted-foreground">
              Platform administrator account created for <strong>{formData.email}</strong>.
            </p>
            <p className="text-sm text-muted-foreground">
              Please check your email for verification instructions. As a platform administrator, 
              you have full system access and responsibilities.
            </p>
          </div>
          <div className="bg-yellow-50 border border-yellow-200 rounded-xl p-4 text-left">
            <h3 className="font-semibold text-yellow-800 mb-2">Important Notice</h3>
            <p className="text-sm text-yellow-700">
              As a platform administrator, you have complete control over the entire system. 
              Please ensure you follow all security protocols and company policies.
            </p>
          </div>
          <Button variant="outline" className="w-full" onClick={() => navigate('/login')}>
            Go to Login
          </Button>
        </div>
      </AuthLayout>
    );
  }

  // Account Details Step
  return (
    <AuthLayout
      title="Platform Administrator Account"
      subtitle="Set up your administrative credentials"
    >
      <div className="space-y-6">
        <button
          onClick={() => setStep('security')}
          className="flex items-center gap-2 text-muted-foreground hover:text-primary transition-colors"
        >
          <X className="w-4 h-4" />
          Back to security verification
        </button>

        <div className="bg-red-50 border border-red-200 rounded-xl p-4">
          <div className="flex items-start gap-3">
            <Shield className="w-5 h-5 text-red-600 flex-shrink-0 mt-0.5" />
            <div>
              <h3 className="font-semibold text-red-800 mb-1">Platform Administrator Access</h3>
              <p className="text-sm text-red-700">
                You are creating a platform administrator account with full system access. 
                Please ensure all information is accurate and secure.
              </p>
            </div>
          </div>
        </div>

        <form onSubmit={handleSubmit} className="space-y-4">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div className="space-y-2">
              <label className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">First Name</label>
              <div className="relative">
                <User className="absolute left-3 top-3 h-4 w-4 text-muted-foreground" />
                <Input
                  name="first_name"
                  type="text"
                  required
                  className="pl-9"
                  placeholder="Enter your first name"
                  value={formData.first_name}
                  onChange={handleChange}
                />
              </div>
            </div>
            <div className="space-y-2">
              <label className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">Last Name</label>
              <div className="relative">
                <User className="absolute left-3 top-3 h-4 w-4 text-muted-foreground" />
                <Input
                  name="last_name"
                  type="text"
                  required
                  className="pl-9"
                  placeholder="Enter your last name"
                  value={formData.last_name}
                  onChange={handleChange}
                />
              </div>
            </div>
          </div>

          <div className="space-y-2">
            <label className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">Administrator Email</label>
            <div className="relative">
              <Mail className="absolute left-3 top-3 h-4 w-4 text-muted-foreground" />
              <Input
                name="email"
                type="email"
                required
                className="pl-9"
                placeholder="Enter your administrator email"
                value={formData.email}
                onChange={handleChange}
              />
            </div>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div className="space-y-2">
              <label className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">Password</label>
              <div className="relative">
                <Lock className="absolute left-3 top-3 h-4 w-4 text-muted-foreground" />
                <Input
                  name="password"
                  type={showPassword ? "text" : "password"}
                  required
                  className="pl-9 pr-10"
                  placeholder="••••••••••••"
                  value={formData.password}
                  onChange={handleChange}
                />
                <button
                  type="button"
                  onClick={() => setShowPassword(!showPassword)}
                  className="absolute right-4 top-1/2 -translate-y-1/2 text-muted-foreground hover:text-primary transition-colors"
                >
                  {showPassword ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
                </button>
              </div>
              <p className="text-[10px] text-muted-foreground">
                Must be at least 12 characters with special requirements
              </p>
            </div>
            <div className="space-y-2">
              <label className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">Confirm Password</label>
              <div className="relative">
                <Lock className="absolute left-3 top-3 h-4 w-4 text-muted-foreground" />
                <Input
                  name="confirm_password"
                  type={showConfirmPassword ? "text" : "password"}
                  required
                  className="pl-9 pr-10"
                  placeholder="••••••••••••"
                  value={formData.confirm_password}
                  onChange={handleChange}
                />
                <button
                  type="button"
                  onClick={() => setShowConfirmPassword(!showConfirmPassword)}
                  className="absolute right-4 top-1/2 -translate-y-1/2 text-muted-foreground hover:text-primary transition-colors"
                >
                  {showConfirmPassword ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
                </button>
              </div>
            </div>
          </div>

          <Button
            type="submit"
            disabled={isLoading}
            className="w-full h-11 text-sm font-bold rounded-xl mt-2"
          >
            {isLoading ? (
              <>
                <Loader2 className="w-4 h-4 animate-spin mr-2" />
                Creating Administrator Account...
              </>
            ) : (
              'Create Administrator Account'
            )}
          </Button>
        </form>
      </div>
    </AuthLayout>
  );
}