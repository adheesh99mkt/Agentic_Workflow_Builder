import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { userService } from '../services/administration/userService';
import { useAuthStore } from '../lib/auth';

export const useUsers = (roleFilter?: string) => {
    const { user } = useAuthStore();
    return useQuery({
        queryKey: ['users', user?.workspaceId, roleFilter],
        queryFn: () => userService.listUsers(roleFilter),
        enabled: !!user?.workspaceId,
    });
};

export const useCreateUser = () => {
    const queryClient = useQueryClient();
    return useMutation({
        mutationFn: userService.createUser,
        onSuccess: () => {
            // Invalidate all user queries (all role filters)
            queryClient.invalidateQueries({ queryKey: ['users'] });
        }
    });
};

export const useInviteUser = () => {
    const queryClient = useQueryClient();
    return useMutation({
        mutationFn: userService.inviteUser,
        onSuccess: () => {
            // Invalidate all user queries (all role filters)
            queryClient.invalidateQueries({ queryKey: ['users'] });
        }
    });
};

export const useUpdateUser = () => {
    const queryClient = useQueryClient();
    return useMutation({
        mutationFn: ({ userId, ...data }: { userId: string; workspace_role_id?: string }) =>
            userService.updateUser(userId, data),
        onSuccess: () => {
            // Invalidate all user queries (all role filters)
            queryClient.invalidateQueries({ queryKey: ['users'] });
        }
    });
};

export const useResendInvitation = () => {
    return useMutation({
        mutationFn: (userId: string) => userService.resendInvitation(userId),
    });
};
