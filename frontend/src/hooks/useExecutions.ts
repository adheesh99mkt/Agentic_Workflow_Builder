import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { executionService } from '../services/studio/executionService';

export const useExecutions = (agentId?: string) => {
    return useQuery({
        queryKey: ['executions', agentId],
        queryFn: () => executionService.getExecutions(agentId),
        refetchInterval: 5000 // Poll every 5s for updates
    });
};

export const useExecution = (id: string) => {
    return useQuery({
        queryKey: ['executions', id],
        queryFn: () => executionService.getExecution(id),
        enabled: !!id
    });
};

export const useRunAgent = () => {
    const queryClient = useQueryClient();
    return useMutation({
        mutationFn: (agentId: string) => executionService.runAgent(agentId),
        onSuccess: () => {
            queryClient.invalidateQueries({ queryKey: ['executions'] });
        }
    });
};
