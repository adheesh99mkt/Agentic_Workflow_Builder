import api from './api';

export interface User {
    id: string;
    tenant_id: string;
    email: string;
    role: string;
    custom_role_id?: string;
    custom_role_name?: string;
    is_active: boolean;
    email_verified: boolean;
    created_at: string;
}

export const userService = {
    listUsers: async (): Promise<User[]> => {
        const response = await api.get('/users/');
        return response.data;
    },

    getCurrentUserInfo: async (): Promise<User> => {
        const response = await api.get('/users/me');
        return response.data;
    },

    createUser: async (userData: { email: string; keycloak_id?: string; role: string; custom_role_id?: string }): Promise<User> => {
        const response = await api.post('/users/', userData);
        return response.data;
    },

    inviteUser: async (inviteData: { email: string; role: string; custom_role_id?: string | null }): Promise<{ message: string; user: User }> => {
        const response = await api.post('/users/invite', inviteData);
        return response.data;
    },

    updateUser: async (userId: string, updateData: { role?: string; custom_role_id?: string | null }): Promise<User> => {
        const response = await api.patch(`/users/${userId}`, updateData);
        return response.data;
    },

    resendInvitation: async (userId: string): Promise<{ message: string }> => {
        const response = await api.post(`/users/${userId}/resend-invitation`);
        return response.data;
    }
};
