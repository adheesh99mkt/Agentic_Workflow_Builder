import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { useAuthStore } from '../lib/auth';
import { userService } from '../services/administration/userService';

/**
 * Hook to fetch current user information from backend
 * This is server state - should use useQuery
 */
export const useCurrentUser = () => {
    const { isAuthenticated } = useAuthStore();
    
    return useQuery({
        queryKey: ['currentUser'],
        queryFn: userService.getCurrentUserInfo,
        enabled: isAuthenticated,
        staleTime: 5 * 60 * 1000, // Cache for 5 minutes
        retry: 1, // Only retry once to avoid infinite loops on auth errors
    });
};

/**
 * Hook to fetch user menu items from backend
 * This is server state - should use useQuery
 */
export const useUserMenu = () => {
    const { isAuthenticated, user } = useAuthStore();
    
    return useQuery({
        queryKey: ['userMenu', user?.id],
        queryFn: async () => {
            const response = await fetch('/api/v1/administration/users/me/menu', {
                credentials: 'include'
            });
            
            if (!response.ok) {
                throw new Error('Failed to fetch menu');
            }
            
            const data = await response.json();
            return data.menu || [];
        },
        enabled: isAuthenticated && !!user?.id,
        staleTime: 10 * 60 * 1000, // Cache menu for 10 minutes
        retry: false, // Don't retry menu fetches to avoid spamming backend
    });
};

/**
 * Hook to initialize auth state
 * Combines local auth state with server data
 */
export const useAuthInitialization = () => {
    const currentUserQuery = useCurrentUser();
    const userMenuQuery = useUserMenu();
    
    return {
        currentUser: currentUserQuery.data,
        userMenu: userMenuQuery.data,
        isLoading: currentUserQuery.isLoading || userMenuQuery.isLoading,
        isError: currentUserQuery.isError || userMenuQuery.isError,
        error: currentUserQuery.error || userMenuQuery.error,
        refetch: async () => {
            await Promise.all([
                currentUserQuery.refetch(),
                userMenuQuery.refetch()
            ]);
        }
    };
};

/**
 * Hook for login/logout mutations
 */
export const useAuthMutations = () => {
    const queryClient = useQueryClient();
    const { login, logout, customLogin } = useAuthStore();
    
    const loginMutation = useMutation({
        mutationFn: login,
        onSuccess: () => {
            // Invalidate and refetch auth-related queries
            queryClient.invalidateQueries({ queryKey: ['currentUser'] });
            queryClient.invalidateQueries({ queryKey: ['userMenu'] });
        }
    });
    
    const customLoginMutation = useMutation({
        mutationFn: customLogin,
        onSuccess: () => {
            queryClient.invalidateQueries({ queryKey: ['currentUser'] });
            queryClient.invalidateQueries({ queryKey: ['userMenu'] });
        }
    });
    
    const logoutMutation = useMutation({
        mutationFn: async () => {
            logout();
        },
        onSuccess: () => {
            // Clear all auth-related cache
            queryClient.removeQueries({ queryKey: ['currentUser'] });
            queryClient.removeQueries({ queryKey: ['userMenu'] });
            queryClient.removeQueries({ queryKey: ['authInit'] });
        }
    });
    
    return {
        login: loginMutation,
        customLogin: customLoginMutation,
        logout: logoutMutation
    };
};