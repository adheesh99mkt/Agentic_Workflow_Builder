/* eslint-disable @typescript-eslint/no-explicit-any */
import api from '../api';

export enum WorkspaceStatus {
    ACTIVE = 'active',
    SUSPENDED = 'suspended',
    INACTIVE = 'inactive'
}

export enum DBType {
    POSTGRES = 'postgres',
    SNOWFLAKE = 'snowflake',
    BIGQUERY = 'bigquery'
}

export interface Workspace {
    id: string;
    name: string;
    slug: string;
    status: WorkspaceStatus;
    db_type: DBType;
    schema_version: number;
    db_config?: any;
    schema_metadata?: any;
    created_at: string;
    updated_at: string;
}

export const workspaceService = {
    listWorkspaces: async (): Promise<Workspace[]> => {
        const response = await api.get('/administration/workspaces/');
        return response.data;
    },

    getWorkspace: async (id: string): Promise<Workspace> => {
        const response = await api.get(`/administration/workspaces/${id}`);
        return response.data;
    },

    createWorkspace: async (data: { name: string; slug: string; db_type: DBType; db_config: any }): Promise<Workspace> => {
        const response = await api.post('/administration/workspaces/', data);
        return response.data;
    },

    updateWorkspace: async (id: string, data: Partial<Workspace>): Promise<Workspace> => {
        const response = await api.patch(`/administration/workspaces/${id}`, data);
        return response.data;
    }
};
