import axios from 'axios';
import { useAuthStore } from '../lib/auth';

const api = axios.create({
    baseURL: '/api/v1', // Proxied by Vite to backend
    headers: {
        'Content-Type': 'application/json',
    },
});

api.interceptors.request.use((config) => {
    const token = useAuthStore.getState().token;
    // If no token exists in store, we might optionally check if Keycloak has one 
    // but for now we rely on the store's token.
    if (token) {
        config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
});

api.interceptors.response.use(
    (response) => response,
    (error) => {
        if (error.response?.status === 401) {
            useAuthStore.getState().logout();
        }
        return Promise.reject(error);
    }
);

export default api;
