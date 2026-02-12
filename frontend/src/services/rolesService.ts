import api from './api';

export interface Role {
    id: string;
    name: string;
    description?: string;
    permissions: string[];
}

export interface WorkspaceRole {
    id: string;
    name: string;
    description?: string;
    is_system_role: boolean;
    master_role_name?: string;
}

export const rolesService = {
    listRoles: async (): Promise<Role[]> => {
        const response = await api.get('/roles/');
        return response.data;
    },

    listWorkspaceRoles: async (): Promise<WorkspaceRole[]> => {
        const response = await api.get('/roles/workspace');
        return response.data;
    },

    createRole: async (data: Omit<Role, 'id'>): Promise<Role> => {
        const response = await api.post('/roles/', data);
        return response.data;
    },

    updateRole: async (id: string, data: Partial<Role>): Promise<Role> => {
        const response = await api.patch(`/roles/${id}`, data);
        return response.data;
    },

    deleteRole: async (id: string): Promise<void> => {
        await api.delete(`/roles/${id}`);
    }
};
