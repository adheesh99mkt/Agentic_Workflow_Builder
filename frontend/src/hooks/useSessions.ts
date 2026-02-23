import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import axios from 'axios';

const API_URL = 'http://localhost:8000/api/v1/sessions';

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
            const { data } = await axios.get<SessionResponse>(`${API_URL}/${sessionId}`, {
                headers: { Authorization: `Bearer ${localStorage.getItem('auth_token')}` }
            });
            return data;
        },
        enabled: !!sessionId,
    });
}

export function useSendMessage() {
    const queryClient = useQueryClient();
    return useMutation({
        mutationFn: async ({ sessionId, message }: { sessionId: string; message: string }) => {
            const { data } = await axios.post(`${API_URL}/${sessionId}/message`, { message }, {
                headers: { Authorization: `Bearer ${localStorage.getItem('auth_token')}` }
            });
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
            const { data } = await axios.post(`${API_URL}/${sessionId}/confirm`, { activate }, {
                headers: { Authorization: `Bearer ${localStorage.getItem('auth_token')}` }
            });
            return data;
        },
        onSuccess: () => {
            queryClient.invalidateQueries({ queryKey: ['agents'] });
        },
    });
}
