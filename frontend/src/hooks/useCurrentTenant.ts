import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { tenantService } from '../services/tenantService';
import { useAuthStore } from '../lib/auth';

export const useCurrentTenant = () => {
    const { user } = useAuthStore();
    return useQuery({
        queryKey: ['tenant', user?.workspaceId],
        queryFn: () => tenantService.getTenant(user!.workspaceId!),
        enabled: !!user?.workspaceId,
    });
};

export const useUpdateTenant = () => {
    const { user } = useAuthStore();
    const queryClient = useQueryClient();

    return useMutation({
        mutationFn: (data: any) => tenantService.updateTenant(user!.workspaceId!, data),
        onSuccess: () => {
            queryClient.invalidateQueries({ queryKey: ['tenant', user?.workspaceId] });
        }
    });
};
