import axios from 'axios';
import { useAuthStore } from '../lib/auth';

const api = axios.create({
    baseURL: '/api/v1',
    withCredentials: true,
    headers: {
        'Content-Type': 'application/json',
    },
});

api.interceptors.request.use(async (config) => {
    // 1. Authorization: We use cookies (withCredentials: true).
    // The Bearer header is only added if a manual token exists (e.g. customLogin).
    const token = useAuthStore.getState().token;
    if (token) {
        config.headers.Authorization = `Bearer ${token}`;
    }

    // 2. Workspace Context: Pull directly from store to ensure isolation.
    // Module-level variables are dangerous as they survive across some reloads.
    const user = useAuthStore.getState().user;
    const workspaceId = user?.workspaceId;

    if (workspaceId && !config.url?.includes('/administration/users/me') && !config.url?.includes('/onboarding')) {
        config.headers['X-Workspace-ID'] = workspaceId;
    }

    return config;
});

api.interceptors.response.use(
    (response) => response,
    async (error) => {
        const originalRequest = error.config;

        // If we get a 401 and haven't already tried to refresh
        if (error.response?.status === 401 && !originalRequest._retry) {
            // Avoid infinite loop if /me or /refresh specifically fails
            if (originalRequest.url?.includes('/administration/users/me') || originalRequest.url?.includes('/profile/auth/refresh')) {
                useAuthStore.getState().logout();
                return Promise.reject(error);
            }

            originalRequest._retry = true;

            try {
                // Attempt to refresh the token
                await fetch('/api/v1/profile/auth/refresh', {
                    method: 'POST',
                    credentials: 'include'
                });

                // Retry the original request
                return api(originalRequest);
            } catch (refreshError) {
                // Refresh failed, logout user
                useAuthStore.getState().logout();
                return Promise.reject(refreshError);
            }
        }

        return Promise.reject(error);
    }
);

export default api;
