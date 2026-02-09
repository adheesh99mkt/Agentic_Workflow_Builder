import api from './api';

export interface SignupRequest {
    first_name: string;
    last_name: string;
    email: string;
    password: string;
    workspace_name: string;
    workspace_slug: string;
}

export interface SignupResponse {
    user_id: string;
    tenant_id: string;
    message: string;
}

export const onboardingService = {
    signup: async (data: SignupRequest): Promise<SignupResponse> => {
        const response = await api.post('/onboarding/signup', data);
        return response.data;
    }
};
