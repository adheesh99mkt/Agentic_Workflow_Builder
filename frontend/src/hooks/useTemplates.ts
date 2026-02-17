import { useQuery, useMutation } from '@tanstack/react-query';
import { templateService } from '../services/studio/templateService';

export const useTemplates = (category?: string) => {
    return useQuery({
        queryKey: ['templates', category],
        queryFn: () => templateService.getTemplates(category)
    });
};

export const useTemplate = (id: string) => {
    return useQuery({
        queryKey: ['templates', id],
        queryFn: () => templateService.getTemplate(id),
        enabled: !!id
    });
};

export const useCloneTemplate = () => {
    return useMutation({
        mutationFn: ({ id, agentName }: { id: string, agentName?: string }) =>
            templateService.cloneTemplate(id, agentName)
    });
};
