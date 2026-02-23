import { Navigate, useLocation } from "react-router-dom";
import { useAuthStore } from "../lib/auth";
import { Loader2 } from "lucide-react";

export function OnboardingRoute({ children }: { children: React.ReactNode }) {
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
  const isAdmin = user?.roles?.includes('consumer_admin') ?? false;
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
