import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { schemaService } from '../services/developer/schemaService.ts';
import { useAuthStore } from '../lib/auth';

export const useSchema = () => {
    const { user } = useAuthStore();
    return useQuery({
        queryKey: ['schema', user?.workspaceId],
        queryFn: schemaService.getCurrentSchema,
        enabled: !!user?.workspaceId, // Don't fetch if no workspace
        retry: false
    });
};

export const useIntrospectSchema = () => {
    const queryClient = useQueryClient();
    return useMutation({
        mutationFn: schemaService.introspectSchema,
        onSuccess: () => {
            queryClient.invalidateQueries({ queryKey: ['schema'] });
        }
    });
};

export const useScanSchema = () => {
    return useMutation({
        mutationFn: schemaService.scanSchema
    });
};

// Deprecated in favor of useIntrospectSchema
export const useUploadSchema = () => {
    const queryClient = useQueryClient();
    return useMutation({
        mutationFn: schemaService.uploadSchema,
        onSuccess: () => {
            queryClient.invalidateQueries({ queryKey: ['schema'] });
        }
    });
};
export const useUpdateSchemaManual = () => {
    const queryClient = useQueryClient();
    return useMutation({
        mutationFn: schemaService.updateSchemaManual,
        onSuccess: () => {
            queryClient.invalidateQueries({ queryKey: ['schema'] });
        }
    });
};
