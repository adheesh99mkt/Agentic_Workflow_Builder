import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { agentService, CreateAgentRequest } from '../services/studio/agentService';

export const useAgents = () => {
    return useQuery({
        queryKey: ['agents'],
        queryFn: agentService.getAgents
    });
};

export const useAgent = (id: string) => {
    return useQuery({
        queryKey: ['agents', id],
        queryFn: () => agentService.getAgent(id),
        enabled: !!id
    });
};

export const useCreateAgent = () => {
    const queryClient = useQueryClient();
    return useMutation({
        mutationFn: (data: CreateAgentRequest) => agentService.createAgent(data),
        onSuccess: () => {
            queryClient.invalidateQueries({ queryKey: ['agents'] });
        }
    });
};

export const useDeleteAgent = () => {
    const queryClient = useQueryClient();
    return useMutation({
        mutationFn: (id: string) => agentService.deleteAgent(id),
        onSuccess: () => {
            queryClient.invalidateQueries({ queryKey: ['agents'] });
        }
    });
};
