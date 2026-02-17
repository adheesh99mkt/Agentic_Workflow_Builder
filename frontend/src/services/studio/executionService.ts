/* eslint-disable @typescript-eslint/no-explicit-any */
import api from '../api';

export interface Execution {
    id: string;
    agent_id: string;
    status: 'PENDING' | 'RUNNING' | 'COMPLETED' | 'FAILED';
    row_count?: number;
    execution_time_ms?: number;
    created_at: string;
    completed_at?: string;
    data?: any;
    error_message?: string;
}

export const executionService = {
    getExecutions: async (agentId?: string) => {
        const params = agentId ? { agent_id: agentId } : {};
        const { data } = await api.get<Execution[]>('/studio/executions/', { params });
        return data;
    },

    getExecution: async (id: string) => {
        const { data } = await api.get<Execution>(`/studio/executions/${id}`);
        return data;
    },

    runAgent: async (agentId: string) => {
        const { data } = await api.post<Execution>('/studio/executions/', { agent_id: agentId });
        return data;
    }
};
