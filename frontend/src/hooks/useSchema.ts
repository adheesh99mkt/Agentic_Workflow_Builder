import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { schemaService } from '../services/schemaService';

export const useSchema = () => {
    return useQuery({
        queryKey: ['schema'],
        queryFn: schemaService.getCurrentSchema,
        retry: false
    });
};

export const useUploadSchema = () => {
    const queryClient = useQueryClient();
    return useMutation({
        mutationFn: schemaService.uploadSchema,
        onSuccess: () => {
            queryClient.invalidateQueries({ queryKey: ['schema'] });
        }
    });
};
