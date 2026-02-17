import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { rolesService, Role, CustomRoleCreate } from '../services/administration/rolesService';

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

export const usePermissions = () => {
    return useQuery({
        queryKey: ['permissions'],
        queryFn: rolesService.listPermissions
    });
};

export const useMasterRoles = () => {
    return useQuery({
        queryKey: ['master-roles'],
        queryFn: rolesService.listMasterRoles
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

export const useCreateCustomRole = () => {
    const queryClient = useQueryClient();
    return useMutation({
        mutationFn: (data: CustomRoleCreate) => rolesService.createCustomRole(data),
        onSuccess: () => {
            // Invalidate all role-related queries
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
