/* eslint-disable @typescript-eslint/no-explicit-any */
import api from '../api';

export interface Agent {
    id: string;
    name: string;
    description?: string;
    engine_type: string;
    status: string;
    created_at: string;
    workflow_definition?: any;
}

export interface CreateAgentRequest {
    name: string;
    description?: string;
    engine_type: string;
    user_input: string;
}

export const agentService = {
    getAgents: async () => {
        // Current backend route: GET /agents/
        const { data } = await api.get<Agent[]>('/studio/agents/');
        return data;
    },

    getAgent: async (id: string) => {
        const { data } = await api.get<Agent>(`/studio/agents/${id}`);
        return data;
    },

    createAgent: async (agent: CreateAgentRequest) => {
        const { data } = await api.post<Agent>('/studio/agents/', agent);
        return data;
    },

    deleteAgent: async (id: string) => {
        await api.delete(`/studio/agents/${id}`);
    }
};
