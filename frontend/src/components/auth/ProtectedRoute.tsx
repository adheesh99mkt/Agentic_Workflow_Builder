import { ReactNode } from 'react';
import { Navigate, useLocation } from 'react-router-dom';
import { useAuthStore } from '../../lib/auth';
import Unauthorized from '../../pages/Unauthorized';

interface ProtectedRouteProps {
    children: ReactNode;
}

export function ProtectedRoute({ children }: ProtectedRouteProps) {
    const { user, isAuthenticated, isLoading } = useAuthStore();
    const location = useLocation();

    // Show loading state while checking authentication
    if (isLoading) {
        return (
            <div className="min-h-screen flex items-center justify-center">
                <div className="text-center">
                    <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary mx-auto"></div>
                    <p className="mt-4 text-muted-foreground">Loading...</p>
                </div>
            </div>
        );
    }

    // Redirect to login if not authenticated
    if (!isAuthenticated || !user) {
        return <Navigate to="/login" state={{ from: location }} replace />;
    }

    // Check if user has permission to access this route
    const currentPath = location.pathname;
    const menuItems = user.menuItems || [];

    // Helper function to check if path matches any menu item
    const hasPermission = () => {
        // Always allow root/dashboard access
        if (currentPath === '/' || currentPath === '/dashboard') {
            return true;
        }

        // Check if current path matches any menu item's url_pattern
        return menuItems.some(item => {
            const pattern = item.url_pattern.replace('/*', ''); // Remove wildcard

            // Exact match
            if (currentPath === pattern) {
                return true;
            }

            // Prefix match (e.g., /agents/* matches /agents/123)
            if (currentPath.startsWith(pattern + '/')) {
                return true;
            }

            return false;
        });
    };

    // Show unauthorized page if no permission
    if (!hasPermission()) {
        return <Unauthorized />;
    }

    // User has permission, render the protected content
    return <>{children}</>;
}
