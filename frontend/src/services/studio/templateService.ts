import api from '../api';

export interface Template {
    id: string;
    name: string;
    description: string;
    engine_type: string;
    category: string;
    tags: string[];
    required_tables: string[];
    organization_type?: string;
}

export interface TemplateListResponse {
    templates: Template[];
    total: number;
    categories: string[];
    organization_types?: string[];
}

export interface CloneTemplateResponse {
    agent_id: string;
    session_id: string;
    message: string;
    next_steps: string[];
}

export const templateService = {
    getTemplates: async (category?: string) => {
        const params = category ? { category } : {};
        const { data } = await api.get<TemplateListResponse>('/studio/templates/', { params });
        return data;
    },

    getTemplate: async (id: string) => {
        const { data } = await api.get<Template>(`/studio/templates/${id}`);
        return data;
    },

    cloneTemplate: async (id: string, agentName?: string) => {
        const { data } = await api.post<CloneTemplateResponse>(`/studio/templates/${id}/clone`, { agent_name: agentName });
        return data;
    }
};
