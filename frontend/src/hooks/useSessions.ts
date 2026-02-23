import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import api from '../services/api';

export interface SessionMessage {
    role: 'user' | 'assistant';
    content: string;
    timestamp: string;
    workflow_updated?: boolean;
}

export interface SessionResponse {
    session_id: string;
    agent_id: string;
    agent_name: string;
    status: string;
    session_type: string;
    messages: SessionMessage[];
    // eslint-disable-next-line @typescript-eslint/no-explicit-any
    context: any;
}

export function useSession(sessionId: string | null) {
    return useQuery({
        queryKey: ['session', sessionId],
        queryFn: async () => {
            if (!sessionId) return null;
            const { data } = await api.get<SessionResponse>(`/sessions/${sessionId}`);
            return data;
        },
        enabled: !!sessionId,
    });
}

export function useSendMessage() {
    const queryClient = useQueryClient();
    return useMutation({
        mutationFn: async ({ sessionId, message }: { sessionId: string; message: string }) => {
            const { data } = await api.post(`/sessions/${sessionId}/message`, { message });
            return data;
        },
        onSuccess: (_, variables) => {
            queryClient.invalidateQueries({ queryKey: ['session', variables.sessionId] });
            queryClient.invalidateQueries({ queryKey: ['agents'] });
        },
    });
}

export function useConfirmAgent() {
    const queryClient = useQueryClient();
    return useMutation({
        mutationFn: async ({ sessionId, activate = true }: { sessionId: string; activate?: boolean }) => {
            const { data } = await api.post(`/sessions/${sessionId}/confirm`, { activate });
            return data;
        },
        onSuccess: () => {
            queryClient.invalidateQueries({ queryKey: ['agents'] });
        },
    });
}
