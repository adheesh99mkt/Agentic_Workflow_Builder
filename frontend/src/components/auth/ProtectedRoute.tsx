import { ReactNode } from 'react';
import { Navigate, useLocation } from 'react-router-dom';
import { useAuthStore } from '../../lib/auth';
import { useUserMenu } from '../../hooks/useAuth';
import Unauthorized from '../../pages/Unauthorized';

interface MenuItem {
    id: string;
    name: string;
    display_name: string;
    route: string;
    icon?: string;
    parent_id?: string;
    display_order: number;
    children?: MenuItem[];
    category?: string;
}

interface ProtectedRouteProps {
    children: ReactNode;
}

export function ProtectedRoute({ children }: ProtectedRouteProps) {
    const { user, isAuthenticated, isLoading } = useAuthStore();
    const { data: menuItems = [], isLoading: menuLoading } = useUserMenu();
    const location = useLocation();

    // Show loading state while checking authentication
    if (isLoading || menuLoading) {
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

    // Helper function to check if path matches any menu item
    const hasPermission = () => {
        // Always allow root/dashboard access
        if (currentPath === '/' || currentPath === '/dashboard' || currentPath === '/home/dashboard') {
            return true;
        }

        // Check if current path matches any menu item's route
        // Flatten menu items to check against both direct items and nested items
        const allMenuItems: MenuItem[] = [];
        
        menuItems.forEach((category: MenuItem) => {
            if (category.children) {
                allMenuItems.push(...category.children);
            }
        });

        return allMenuItems.some((item: MenuItem) => {
            // Use the route attribute for permission checking - this is the primary navigation path
            const route = item.route;
            if (!route) return false;
            
            // Exact match
            if (currentPath === route) {
                return true;
            }
            
            // Prefix match for dynamic routes (e.g., /agents/* matches /agents/create)
            if (currentPath.startsWith(route + '/') && route !== '/') {
                return true;
            }
            
            // Special case for root path matching dashboard
            if (route === '/' && (currentPath === '/' || currentPath === '/dashboard' || currentPath === '/home/dashboard')) {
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