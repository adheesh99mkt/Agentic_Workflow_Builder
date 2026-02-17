import { BrowserRouter, Routes, Route, Navigate, useLocation } from 'react-router-dom';
import { useEffect, lazy, Suspense } from 'react';
import { MainLayout } from './components/layout/MainLayout';

// Lazy load pages for better performance
const Dashboard = lazy(() => import('./pages/Dashboard').then(module => ({ default: module.Dashboard })));
const Agents = lazy(() => import('./pages/Agents').then(module => ({ default: module.Agents })));
const AgentDetails = lazy(() => import('./pages/AgentDetails').then(module => ({ default: module.AgentDetails })));
const Templates = lazy(() => import('./pages/Templates').then(module => ({ default: module.Templates })));
const CreateAgent = lazy(() => import('./pages/CreateAgent').then(module => ({ default: module.CreateAgent })));
const Executions = lazy(() => import('./pages/Executions').then(module => ({ default: module.Executions })));
const Schema = lazy(() => import('./pages/Schema').then(module => ({ default: module.Schema })));
const WelcomingPage = lazy(() => import('./pages/auth/WelcomingPage').then(module => ({ default: module.WelcomingPage })));
const EnhancedSignup = lazy(() => import('./pages/auth/Signup').then(module => ({ default: module.EnhancedSignup })));
const Callback = lazy(() => import('./pages/auth/Callback').then(module => ({ default: module.Callback })));
const Onboarding = lazy(() => import('./pages/auth/Onboarding').then(module => ({ default: module.Onboarding })));
const Users = lazy(() => import('./pages/Users').then(module => ({ default: module.Users })));
const Workspaces = lazy(() => import('./pages/Workspaces').then(module => ({ default: module.Workspaces })));
const Consumers = lazy(() => import('./pages/Consumers').then(module => ({ default: module.Consumers })));
const DatabaseDetails = lazy(() => import('./pages/DatabaseDetails').then(module => ({ default: module.DatabaseDetails })));
const Roles = lazy(() => import('./pages/Roles').then(module => ({ default: module.Roles })));
const ProfileView = lazy(() => import('./pages/profile/ProfileView').then(module => ({ default: module.ProfileView })));
const PlatformAdminSignup = lazy(() => import('./pages/auth/PlatformAdminSignup').then(module => ({ default: module.PlatformAdminSignup })));

// Fallback component for loading states


import { useAuthStore } from './lib/auth';
import { Loader2 } from 'lucide-react';
import { ProtectedRoute } from './components/auth/ProtectedRoute';

// Onboarding Route Guard (special case)
function OnboardingRoute({ children }: { children: React.ReactNode }) {
  const { isAuthenticated, user, isLoading } = useAuthStore();
  const location = useLocation();

  if (isLoading) {
    return (
      <div className="min-h-screen h-[100dvh] w-full flex items-center justify-center bg-background">
        <Loader2 className="w-8 h-8 animate-spin text-primary bg-background opacity-60" />
      </div>
    );
  }
  if (!isAuthenticated) {
    return <Navigate to="/login" state={{ from: location }} replace />;
  }

  // Distinguish between different admin levels
  const isSuperAdmin = user?.roles?.includes('platform_admin') ?? false;
  const isAdmin = user?.roles?.includes('workspace_admin') ?? false;
  const hasAdminAccess = isSuperAdmin || isAdmin;

  // FIXED: Platform admins don't have workspaceId (workspace_id = NULL), skip onboarding check
  // If authenticated but no workspace:
  if (isAuthenticated && !user?.workspaceId && location.pathname !== '/onboarding') {
    // Platform admins don't need a workspace/workspace
    if (isSuperAdmin) {
      return <>{children}</>;
    }

    if (hasAdminAccess) {
      return <Navigate to="/onboarding" replace />;
    } else {
      // Regular user but no assigned workspace yet
      return (
        <div className="min-h-screen h-[100dvh] w-full flex flex-col items-center justify-center bg-background p-4 text-center">
          <h1 className="text-2xl font-bold mb-2">Access Pending</h1>
          <p className="text-muted-foreground mb-4">Your account is authenticated, but you haven't been assigned to a workspace yet.</p>
          <p className="text-sm">Please contact your administrator to get access.</p>
          <button
            onClick={() => useAuthStore.getState().logout()}
            className="mt-6 h-11 px-4 bg-primary text-primary-foreground rounded-md hover:opacity-90 transition-opacity"
          >
            Logout
          </button>
        </div>
      );
    }
  }

  // If authenticated AND has workspace, prevent going back to onboarding
  if (isAuthenticated && user?.workspaceId && location.pathname === '/onboarding') {
    return <Navigate to="/" replace />;
  }

  return <>{children}</>;
}

// Placeholder for new modules
const PlaceholderPage = ({ title }: { title: string }) => (
  <div className="p-4 sm:p-6 lg:p-8">
    <h1 className="text-2xl font-bold mb-4 text-foreground">{title}</h1>
    <div className="p-12 border-2 border-dashed border-muted rounded-lg flex flex-col items-center justify-center text-muted-foreground bg-muted/20">
      <div className="w-16 h-16 bg-muted rounded-full mb-4 flex items-center justify-center">
        <Loader2 className="w-8 h-8" />
      </div>
      <p className="text-lg font-medium">Coming Soon</p>
      <p className="text-sm">This module is currently under development.</p>
    </div>
  </div>
);

function App() {
  const init = useAuthStore((state) => state.init);
  const isAuthenticated = useAuthStore((state) => state.isAuthenticated);

  // Initialize auth state on app startup (only if user appears authenticated from localStorage)
  useEffect(() => {
    // Only call init() if we think the user is authenticated (based on localStorage)
    // This prevents unnecessary 401 errors on initial page load
    if (isAuthenticated) {
      init();
    }
  }, [init, isAuthenticated]);

  return (
    <BrowserRouter>
      <Suspense fallback={null}>
        <Routes>
          <Route path="/login" element={<WelcomingPage />} />
          <Route path="/signup" element={<EnhancedSignup />} />
          <Route path="/signup/platform_admin" element={<PlatformAdminSignup />} />
          <Route path="/callback" element={<Callback />} />

          <Route path="/onboarding" element={
            <OnboardingRoute>
              <Onboarding />
            </OnboardingRoute>
          } />

          <Route path="/" element={
            <ProtectedRoute>
              <MainLayout />
            </ProtectedRoute>
          }>
            <Route index element={<Dashboard />} />
            <Route path="/home/dashboard" element={<Dashboard />} />
            <Route path="/studio/agents" element={<Agents />} />
            <Route path="/studio/agents/create" element={<CreateAgent />} />
            <Route path="/studio/agents/:agentId" element={<AgentDetails />} />
            <Route path="/studio/templates" element={<Templates />} />
            {/* <Route path="studio/library" element={<Templates />} /> */}
            <Route path="/executions" element={<Executions />} />
            <Route path="/developer/db_schema" element={<Schema />} />

            {/* Dynamic permission-based routes (no hardcoded role checks) */}
            <Route path="/administration/workspaces" element={<Workspaces />} />
            <Route path="/administration/consumers" element={<Consumers />} />
            <Route path="/administration/users" element={<Users />} />
            <Route path="/developer/db_config" element={<DatabaseDetails />} />
            <Route path="/administration/roles" element={<Roles />} />
            <Route path="/developer/api_key" element={<PlaceholderPage title="API Key Management" />} />
            <Route path="/profile/view" element={<ProfileView />} />
            <Route path="/profile/theme" element={<ProfileView />} />
          </Route>

          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </Suspense>
    </BrowserRouter>
  );
}

export default App;
