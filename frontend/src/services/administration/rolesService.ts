import api from '../api';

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

export interface Permission {
    id: string;
    name: string;
    display_name: string;
    description?: string;
    menu_category?: string;
    url_pattern: string;
    http_method: string;
    is_menu_item: boolean;
    icon?: string;
    sort_order: number;
}

export interface MasterRole {
    id: string;
    name: string;
    display_name: string;
    description?: string;
    is_system_role: boolean;
    hierarchy_level: number;
}

export interface CustomRoleCreate {
    name: string;
    description?: string;
    base_role_id: string; // UUID of master_role
    permission_ids: string[]; // UUIDs of permissions
}

export interface CustomRoleResponse {
    id: string;
    name: string;
    description?: string;
    base_role_name: string;
    permission_count: number;
    workspace_id: string;
    created_at: string;
}

export const rolesService = {
    // Legacy role endpoints (string-based permissions)
    listRoles: async (): Promise<Role[]> => {
        const response = await api.get('/administration/roles/');
        return response.data;
    },

    listWorkspaceRoles: async (): Promise<WorkspaceRole[]> => {
        const response = await api.get('/administration/roles/workspace');
        return response.data;
    },

    createRole: async (data: Omit<Role, 'id'>): Promise<Role> => {
        const response = await api.post('/administration/roles/', data);
        return response.data;
    },

    updateRole: async (id: string, data: Partial<Role>): Promise<Role> => {
        const response = await api.patch(`/administration/roles/${id}`, data);
        return response.data;
    },

    deleteRole: async (id: string): Promise<void> => {
        await api.delete(`/administration/roles/${id}`);
    },

    // UUID-based endpoints (recommended)
    listPermissions: async (): Promise<Permission[]> => {
        const response = await api.get('/administration/roles/permissions');
        return response.data;
    },

    listMasterRoles: async (): Promise<MasterRole[]> => {
        const response = await api.get('/administration/roles/master-roles');
        return response.data;
    },

    createCustomRole: async (data: CustomRoleCreate): Promise<CustomRoleResponse> => {
        const response = await api.post('/administration/roles/custom', data);
        return response.data;
    }
};
