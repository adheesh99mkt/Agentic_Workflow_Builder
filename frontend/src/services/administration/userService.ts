import api from '../api';

export interface WorkspaceRole {
    id: string;
    master_role_id: string;
    master_role_name: string;
    is_system_role: boolean;
    custom_role_name?: string;
    custom_role_description?: string;
}

export interface User {
    id: string;
    workspace_id: string;
    email: string;
    role: string;
    workspace_role_id?: string;
    workspace_role?: WorkspaceRole;
    is_active: boolean;
    email_verified: boolean;
    created_at: string;
}

export const userService = {
    listUsers: async (roleFilter?: string): Promise<User[]> => {
        const params = roleFilter ? { role_filter: roleFilter } : {};
        const response = await api.get('/administration/users/', { params });
        return response.data;
    },

    getCurrentUserInfo: async (): Promise<User> => {
        const response = await api.get('/administration/users/me');
        return response.data;
    },

    createUser: async (userData: { email: string; keycloak_id?: string; role?: string; workspace_role_id?: string }): Promise<User> => {
        const response = await api.post('/administration/users/', userData);
        return response.data;
    },

    inviteUser: async (inviteData: { email: string; workspace_role_id: string }): Promise<{ message: string; user: User }> => {
        const response = await api.post('/administration/users/invite', inviteData);
        return response.data;
    },

    updateUser: async (userId: string, updateData: { workspace_role_id?: string }): Promise<User> => {
        const response = await api.patch(`/administration/users/${userId}`, updateData);
        return response.data;
    },

    resendInvitation: async (userId: string): Promise<{ message: string }> => {
        const response = await api.post(`/administration/users/${userId}/resend-invitation`);
        return response.data;
    }
};
