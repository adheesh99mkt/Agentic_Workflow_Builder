import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import {
    consumersService,
    CreateConsumerRequest,
    UpdateWorkspaceConfigRequest
} from '../services/administration/consumersService';

/**
 * Fetch all consumers
 */
export const useConsumers = () => {
    return useQuery({
        queryKey: ['consumers'],
        queryFn: consumersService.listConsumers,
        staleTime: 30000,
        retry: 1
    });
};

/**
 * Fetch single consumer with details
 */
export const useConsumer = (consumerId: string | undefined) => {
    return useQuery({
        queryKey: ['consumer', consumerId],
        queryFn: () => consumersService.getConsumer(consumerId!),
        enabled: !!consumerId,
        staleTime: 30000,
        retry: 1
    });
};

/**
 * Fetch consumer workspaces
 */
export const useConsumerWorkspaces = (consumerId: string | undefined) => {
    return useQuery({
        queryKey: ['consumer-workspaces', consumerId],
        queryFn: () =>
            consumersService.listConsumerWorkspaces(consumerId!),
        enabled: !!consumerId,
        staleTime: 30000,
        retry: 1
    });
};

/**
 * Create consumer
 */
export const useCreateConsumer = () => {
    const queryClient = useQueryClient();

    return useMutation({
        mutationFn: (data: CreateConsumerRequest) =>
            consumersService.createConsumer(data),
        onSuccess: () => {
            queryClient.invalidateQueries({ queryKey: ['consumers'] });
        }
    });
};

/**
 * Update workspace configuration
 */
export const useUpdateWorkspaceConfig = () => {
    const queryClient = useQueryClient();

    return useMutation({
        mutationFn: ({
            consumerId,
            data
        }: {
            consumerId: string;
            data: UpdateWorkspaceConfigRequest;
        }) =>
            consumersService.updateWorkspaceConfig(consumerId, data),
        onSuccess: (_, variables) => {
            queryClient.invalidateQueries({ queryKey: ['consumers'] });
            queryClient.invalidateQueries({
                queryKey: ['consumer', variables.consumerId]
            });
        }
    });
};
