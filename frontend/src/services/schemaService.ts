import api from './api';

export const schemaService = {
    getCurrentSchema: async () => {
        const { data } = await api.get('/schema/current');
        return data;
    },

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
        // Helper to trigger download
        const url = window.URL.createObjectURL(new Blob([response.data]));
        const link = document.createElement('a');
        link.href = url;
        link.setAttribute('download', 'schema_template.csv');
        document.body.appendChild(link);
        link.click();
        link.remove();
    }
};
