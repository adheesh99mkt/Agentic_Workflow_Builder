import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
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
const ProfileView = lazy(() => import('./pages/ProfileView').then(module => ({ default: module.ProfileView })));
const PlatformAdminSignup = lazy(() => import('./pages/auth/PlatformAdminSignup').then(module => ({ default: module.PlatformAdminSignup })));
const ColorDemo = lazy(() => import('./pages/ColorDemo').then(module => ({ default: module.ColorDemo })));
const ThemePage = lazy(() => import('./pages/ThemePage').then(module => ({ default: module.ThemePage })));

// Fallback component for loading states


import { useAuthStore } from './lib/auth';
import { ProtectedRoute } from './components/auth/ProtectedRoute';
import { PlaceholderPage } from './pages/PlaceholderPage';
import { OnboardingRoute } from './utils/onboarding-route';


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
            <Route path="/dashboard" element={<Dashboard />} />
            <Route path="/agents" element={<Agents />} />
            <Route path="/agents/create" element={<CreateAgent />} />
            <Route path="/agents/:agentId" element={<AgentDetails />} />
            <Route path="/templates" element={<Templates />} />
            {/* <Route path="library" element={<Templates />} /> */}
            <Route path="/executions" element={<Executions />} />
            <Route path="/db_schema" element={<Schema />} />

            {/* Dynamic permission-based routes (no hardcoded role checks) */}
            <Route path="/workspaces" element={<Workspaces />} />
            <Route path="/consumers" element={<Consumers />} />
            <Route path="/users" element={<Users />} />
            <Route path="/db_config" element={<DatabaseDetails />} />
            <Route path="/roles" element={<Roles />} />
            <Route path="/api_key" element={<PlaceholderPage title="API Key Management" />} />
            <Route path="/view" element={<ProfileView />} />
            <Route path="/theme" element={<ThemePage />} />
            <Route path="/colors" element={<ColorDemo />} />
          </Route>

          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </Suspense>
    </BrowserRouter>
  );
}

export default App;
