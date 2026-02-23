/* eslint-disable @typescript-eslint/no-explicit-any */
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { workspaceService } from '../services/administration/workspaceService';
import { useAuthStore } from '../lib/auth';

export const useCurrentWorkspace = () => {
    const { user } = useAuthStore();
    return useQuery({
        queryKey: ['workspace', user?.workspaceId],
        queryFn: () => workspaceService.getWorkspace(user!.workspaceId!),
        enabled: !!user?.workspaceId,
    });
};

export const useUpdateWorkspace = () => {
    const { user } = useAuthStore();
    const queryClient = useQueryClient();

    return useMutation({
        mutationFn: (data: any) => {
            if (!user?.workspaceId) throw new Error('No workspace ID available');
            return workspaceService.updateWorkspace(user.workspaceId, data);
        },
        onSuccess: () => {
            queryClient.invalidateQueries({ queryKey: ['workspace', user?.workspaceId] });
        }
    });
};
