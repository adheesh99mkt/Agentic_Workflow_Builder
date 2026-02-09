import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { userService } from '../services/userService';
import { useAuthStore } from '../lib/auth';

export const useUsers = () => {
    const { user } = useAuthStore();
    return useQuery({
        queryKey: ['users', user?.workspaceId],
        queryFn: userService.listUsers,
        enabled: !!user?.workspaceId,
    });
};

export const useCreateUser = () => {
    const queryClient = useQueryClient();
    const { user } = useAuthStore();
    return useMutation({
        mutationFn: userService.createUser,
        onSuccess: () => {
            queryClient.invalidateQueries({ queryKey: ['users', user?.workspaceId] });
        }
    });
};

export const useInviteUser = () => {
    const queryClient = useQueryClient();
    const { user } = useAuthStore();
    return useMutation({
        mutationFn: userService.inviteUser,
        onSuccess: () => {
            queryClient.invalidateQueries({ queryKey: ['users', user?.workspaceId] });
        }
    });
};

export const useUpdateUser = () => {
    const queryClient = useQueryClient();
    const { user } = useAuthStore();
    return useMutation({
        mutationFn: ({ userId, ...data }: { userId: string; role?: string; custom_role_id?: string | null }) =>
            userService.updateUser(userId, data),
        onSuccess: () => {
            queryClient.invalidateQueries({ queryKey: ['users', user?.workspaceId] });
        }
    });
};

export const useResendInvitation = () => {
    return useMutation({
        mutationFn: (userId: string) => userService.resendInvitation(userId),
    });
};
