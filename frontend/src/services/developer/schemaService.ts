import api from '../api';
import { SchemaMetadata, SchemaResponse, RelationshipItem, RelationshipCreate } from '../../types/schema'

export const schemaService = {
    getCurrentSchema: async (): Promise<SchemaResponse> => {
        const { data } = await api.get('/schema/current');
        return data;
    },

    introspectSchema: async () => {
        const { data } = await api.post('/schema/introspect');
        return data;
    },

    scanSchema: async (): Promise<SchemaMetadata> => {
        const { data } = await api.post('/schema/scan');
        return data;
    },

    // CSV Upload logic deprecated in favor of Introspection
    uploadSchema: async (file: File) => {
        const formData = new FormData();
        formData.append('file', file);

        const { data } = await api.post('/schema/upload', formData, {
            headers: {
                'Content-Type': 'multipart/form-data',
            },
        });
        return data;
    },

    downloadTemplate: async () => {
        const response = await api.get('/schema/template', { responseType: 'blob' });
        const url = window.URL.createObjectURL(new Blob([response.data]));
        const link = document.createElement('a');
        link.href = url;
        link.setAttribute('download', 'schema_template.csv');
        document.body.appendChild(link);
        link.click();
        link.remove();
    },

    updateSchemaManual: async (metadata: SchemaMetadata) => {
        const { data } = await api.post('/schema/manual', { schema_metadata: metadata });
        return data;
    },

    // FK Relationship management
    listRelationships: async (): Promise<{ relationships: RelationshipItem[] }> => {
        const { data } = await api.get('/schema/relationships');
        return data;
    },

    addRelationship: async (rel: RelationshipCreate): Promise<void> => {
        await api.post('/schema/relationships', rel);
    },

    deleteRelationship: async (fromTable: string, fromColumn: string): Promise<void> => {
        await api.delete(`/schema/relationships/${fromTable}/${fromColumn}`);
    },

    getDBViews: async (): Promise<{ views: Record<string, any> }> => {
        const { data } = await api.get('/schema/db-views');
        return data;
    },
};
