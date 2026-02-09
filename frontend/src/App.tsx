import { BrowserRouter, Routes, Route, Navigate, useLocation } from 'react-router-dom';
import { MainLayout } from './components/layout/MainLayout';
import { Dashboard } from './pages/Dashboard';
import { Agents } from './pages/Agents';
import { AgentDetails } from './pages/AgentDetails';
import { Templates } from './pages/Templates';
import { CreateAgent } from './pages/CreateAgent';
import { Executions } from './pages/Executions';
import { Schema } from './pages/Schema';
import { Login } from './pages/auth/Login';
import { Signup } from './pages/auth/Signup';
import { Callback } from './pages/auth/Callback';
import { Onboarding } from './pages/auth/Onboarding';
import { useAuthStore } from './lib/auth';
import { Users } from './pages/Users';
import { Tenants } from './pages/Tenants';
import { DatabaseDetails } from './pages/DatabaseDetails';
import { Roles } from './pages/Roles';

import { Loader2 } from 'lucide-react';

// Protected Route Component
function ProtectedRoute({ children }: { children: React.ReactNode }) {
  const { isAuthenticated, user, isLoading } = useAuthStore();
  const location = useLocation();

  if (isLoading) {
    return (
      <div className="h-screen w-full flex items-center justify-center bg-background">
        <Loader2 className="w-8 h-8 animate-spin text-primary" />
      </div>
    );
  }

  if (!isAuthenticated) {
    return <Navigate to="/login" state={{ from: location }} replace />;
  }

  // Distinguish between different admin levels
  const isSuperAdmin = user?.roles?.includes('platform_admin') ?? false;
  const isAdmin = user?.roles?.includes('tenant_admin') ?? false;
  const hasAdminAccess = isSuperAdmin || isAdmin;

  // If authenticated but no workspace:
  if (isAuthenticated && !user?.workspaceId && location.pathname !== '/onboarding') {
    if (hasAdminAccess) {
      return <Navigate to="/onboarding" replace />;
    } else {
      // Regular user but no assigned workspace yet
      return (
        <div className="h-screen w-full flex flex-col items-center justify-center bg-background p-4 text-center">
          <h1 className="text-2xl font-bold mb-2">Access Pending</h1>
          <p className="text-muted-foreground mb-4">Your account is authenticated, but you haven't been assigned to a workspace yet.</p>
          <p className="text-sm">Please contact your administrator to get access.</p>
          <button
            onClick={() => useAuthStore.getState().logout()}
            className="mt-6 px-4 py-2 bg-primary text-primary-foreground rounded-md hover:opacity-90 transition-opacity"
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
  <div className="p-8">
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

// Helper for Admin routes (platform_admin or tenant_admin)
function AdminRoute({ children }: { children: React.ReactNode }) {
  const { user } = useAuthStore();
  const hasAdminAccess = user?.roles?.some(role => ['platform_admin', 'tenant_admin'].includes(role));

  if (!hasAdminAccess) return <Navigate to="/" replace />;
  return <>{children}</>;
}

// Helper for Super Admin routes (platform_admin only)
function SuperAdminRoute({ children }: { children: React.ReactNode }) {
  const { user } = useAuthStore();
  const isSuperAdmin = user?.roles?.includes('platform_admin');

  if (!isSuperAdmin) return <Navigate to="/" replace />;
  return <>{children}</>;
}

function App() {
  return (
    <BrowserRouter>
      <Routes>
        {/* ... Public Routes ... */}
        <Route path="/login" element={<Login />} />
        <Route path="/signup" element={<Signup />} />
        <Route path="/callback" element={<Callback />} />

        <Route path="/onboarding" element={
          <ProtectedRoute>
            <Onboarding />
          </ProtectedRoute>
        } />

        {/* Protected App Routes */}
        <Route path="/" element={
          <ProtectedRoute>
            <MainLayout />
          </ProtectedRoute>
        }>
          <Route index element={<Dashboard />} />
          <Route path="agents" element={<Agents />} />
          <Route path="agents/create" element={<CreateAgent />} />
          <Route path="agents/:agentId" element={<AgentDetails />} />
          <Route path="templates" element={<Templates />} />
          <Route path="library" element={<Templates />} />
          <Route path="executions" element={<Executions />} />
          <Route path="schema" element={<Schema />} />

          {/* New RBAC Modules */}
          <Route path="tenants" element={
            <SuperAdminRoute>
              <Tenants />
            </SuperAdminRoute>
          } />
          <Route path="users" element={
            <AdminRoute>
              <Users />
            </AdminRoute>
          } />
          <Route path="database" element={<DatabaseDetails />} />
          <Route path="roles" element={
            <AdminRoute>
              <Roles />
            </AdminRoute>
          } />
          <Route path="api-keys" element={<PlaceholderPage title="API Key Management" />} />
        </Route>

        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
  );
}

export default App;
