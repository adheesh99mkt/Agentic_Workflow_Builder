import api from './api';

export enum TenantStatus {
    ACTIVE = 'active',
    SUSPENDED = 'suspended',
    INACTIVE = 'inactive'
}

export enum DBType {
    POSTGRES = 'postgres',
    SNOWFLAKE = 'snowflake',
    BIGQUERY = 'bigquery'
}

export interface Tenant {
    id: string;
    name: string;
    slug: string;
    status: TenantStatus;
    db_type: DBType;
    schema_version: number;
    db_config?: any;
    schema_metadata?: any;
    created_at: string;
    updated_at: string;
}

export const tenantService = {
    listTenants: async (): Promise<Tenant[]> => {
        const response = await api.get('/tenants/');
        return response.data;
    },

    getTenant: async (id: string): Promise<Tenant> => {
        const response = await api.get(`/tenants/${id}`);
        return response.data;
    },

    createTenant: async (data: { name: string; slug: string; db_type: DBType; db_config: any }): Promise<Tenant> => {
        const response = await api.post('/tenants/', data);
        return response.data;
    },

    updateTenant: async (id: string, data: Partial<Tenant>): Promise<Tenant> => {
        const response = await api.patch(`/tenants/${id}`, data);
        return response.data;
    }
};
