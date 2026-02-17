import api from '../api';

export interface Consumer {
    id: string;
    name: string;
    slug: string;
    status: string;
    db_type: string;
    workspace_count: number;
    max_workspaces: number;
    workspace_config: WorkspaceConfig;
    // eslint-disable-next-line @typescript-eslint/no-explicit-any
    db_config?: any;
    created_at: string;
    updated_at: string;
}

export interface WorkspaceConfig {
    db_type_allowed: string[];
    db_type_default: string;
    naming_pattern: string;
    naming_prefix: string;
    naming_suffix: string;
    allowed_domains: string[];
    allowed_templates: string[];
    max_workspaces: number;
    auto_inherit_db_config: boolean;
}

export interface WorkspaceSummary {
    id: string;
    name: string;
    slug: string;
    status: string;
    db_type: string;
    created_at: string;
}

export interface ConsumerDetail extends Consumer {
    workspaces: WorkspaceSummary[];
}

export interface CreateConsumerRequest {
    name: string;
    slug: string;
    db_type: string;
    db_config: {
        host: string;
        port: number;
        database: string;
        username: string;
        password: string;
        ssl_enabled?: boolean;
    };
    workspace_config?: Partial<WorkspaceConfig>;
}

export interface UpdateWorkspaceConfigRequest {
    workspace_config: WorkspaceConfig;
}

export const consumersService = {
    /**
     * List all consumers
     */
    listConsumers: async (): Promise<Consumer[]> => {
        const response = await api.get('/administration/consumers');
        return response.data;
    },

    /**
     * Get consumer details with workspaces
     */
    getConsumer: async (consumerId: string): Promise<ConsumerDetail> => {
        const response = await api.get(`/administration/consumers/${consumerId}`);
        return response.data;
    },

    /**
     * Create a new consumer
     */
    createConsumer: async (data: CreateConsumerRequest): Promise<Consumer> => {
        const response = await api.post('/administration/consumers', data);
        return response.data;
    },

    /**
     * Update consumer workspace configuration
     */
    updateWorkspaceConfig: async (
        consumerId: string,
        data: UpdateWorkspaceConfigRequest
    ): Promise<Consumer> => {
        const response = await api.put(
            `/administration/consumers/${consumerId}/workspace-config`,
            data
        );
        return response.data;
    },

    /**
     * List workspaces under a consumer
     */
    listConsumerWorkspaces: async (
        consumerId: string
    ): Promise<WorkspaceSummary[]> => {
        const response = await api.get(
            `/administration/consumers/${consumerId}/workspaces`
        );
        return response.data;
    }
};
