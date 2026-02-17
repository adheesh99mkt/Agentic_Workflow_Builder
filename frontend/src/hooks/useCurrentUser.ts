import { useQuery } from '@tanstack/react-query';
import { userService } from '../services/administration/userService';
import { useAuthStore } from '../lib/auth';

/**
 * Hook to get current user information from the backend
 * This includes workspace_id and role, avoiding local storage
 */
export const useCurrentUser = () => {
    const { isAuthenticated } = useAuthStore();

    return useQuery({
        queryKey: ['currentUser'],
        queryFn: userService.getCurrentUserInfo,
        enabled: isAuthenticated,
        staleTime: 5 * 60 * 1000, // Cache for 5 minutes
    });
};
