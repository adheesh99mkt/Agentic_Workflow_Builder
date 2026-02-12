import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { rolesService, Role } from '../services/rolesService';

export const useRoles = () => {
    return useQuery({
        queryKey: ['roles'],
        queryFn: rolesService.listRoles
    });
};

export const useWorkspaceRoles = () => {
    return useQuery({
        queryKey: ['workspace-roles'],
        queryFn: rolesService.listWorkspaceRoles
    });
};

export const useCreateRole = () => {
    const queryClient = useQueryClient();
    return useMutation({
        mutationFn: (data: Omit<Role, 'id'>) => rolesService.createRole(data),
        onSuccess: () => {
            // Invalidate both query keys to ensure UI updates immediately
            queryClient.invalidateQueries({ queryKey: ['roles'] });
            queryClient.invalidateQueries({ queryKey: ['workspace-roles'] });
        }
    });
};

export const useUpdateRole = () => {
    const queryClient = useQueryClient();
    return useMutation({
        mutationFn: ({ id, data }: { id: string, data: Partial<Role> }) => rolesService.updateRole(id, data),
        onSuccess: () => {
            // Invalidate both query keys to ensure UI updates immediately
            queryClient.invalidateQueries({ queryKey: ['roles'] });
            queryClient.invalidateQueries({ queryKey: ['workspace-roles'] });
        }
    });
};

export const useDeleteRole = () => {
    const queryClient = useQueryClient();
    return useMutation({
        mutationFn: (id: string) => rolesService.deleteRole(id),
        onSuccess: () => {
            // Invalidate both query keys to ensure UI updates immediately
            queryClient.invalidateQueries({ queryKey: ['roles'] });
            queryClient.invalidateQueries({ queryKey: ['workspace-roles'] });
        }
    });
};
