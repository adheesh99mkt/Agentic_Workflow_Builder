import api from '../api';
import { SchemaMetadata, SchemaResponse } from '../../types/schema'

export const schemaService = {
    getCurrentSchema: async (): Promise<SchemaResponse> => {
        const { data } = await api.get('/developer/schema/current');
        return data;
    },

    introspectSchema: async () => {
        const { data } = await api.post('/developer/schema/introspect');
        return data;
    },

    scanSchema: async (): Promise<SchemaMetadata> => {
        const { data } = await api.post('/developer/schema/scan');
        return data;
    },

    // CSV Upload logic deprecated in favor of Introspection
    uploadSchema: async (file: File) => {
        const formData = new FormData();
        formData.append('file', file);

        const { data } = await api.post('/developer/schema/upload', formData, {
            headers: {
                'Content-Type': 'multipart/form-data',
            },
        });
        return data;
    },

    downloadTemplate: async () => {
        const response = await api.get('/developer/schema/template', { responseType: 'blob' });
        const url = window.URL.createObjectURL(new Blob([response.data]));
        const link = document.createElement('a');
        link.href = url;
        link.setAttribute('download', 'schema_template.csv');
        document.body.appendChild(link);
        link.click();
        link.remove();
    },

    updateSchemaManual: async (metadata: SchemaMetadata) => {
        const { data } = await api.post('/developer/schema/manual', { schema_metadata: metadata });
        return data;
    }
};
