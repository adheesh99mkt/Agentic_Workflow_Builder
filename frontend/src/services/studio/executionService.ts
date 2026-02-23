/* eslint-disable @typescript-eslint/no-explicit-any */
import api from '../api';

export interface ColumnStats {
    min: number;
    max: number;
    avg: number;
    total: number;
}

export interface ChartSuggestion {
    type: string;
    title: string;
    description?: string;
    config?: Record<string, any>;
    priority?: number;
}

export interface QueryResults {
    columns: string[];
    rows: Record<string, any>[];
    row_count: number;
}

export interface ExecutionData {
    summary?: string;
    query_results?: QueryResults;
    // Report-specific
    stats?: Record<string, ColumnStats>;
    // Analysis-specific
    insights?: string[];
    risk_score?: number;
    analysis?: {
        rules_applied?: any[];
        anomalies?: any[];
        data_quality?: { score: number };
        trends?: any[];
    };
    chart_suggestions?: ChartSuggestion[];
    row_count?: number;
    execution_time_ms?: number;
}

export interface Execution {
    id: string;
    agent_id: string;
    status: 'PENDING' | 'RUNNING' | 'COMPLETED' | 'FAILED';
    row_count?: number;
    execution_time_ms?: number;
    created_at: string;
    completed_at?: string;
    data?: ExecutionData;
    error_message?: string;
}

export const executionService = {
    getExecutions: async (agentId?: string) => {
        const params = agentId ? { agent_id: agentId } : {};
        const { data } = await api.get<Execution[]>('/executions/', { params });
        return data;
    },

    getExecution: async (id: string) => {
        const { data } = await api.get<Execution>(`/executions/${id}`);
        return data;
    },

    runAgent: async (agentId: string) => {
        const { data } = await api.post<Execution>('/executions/', { agent_id: agentId });
        return data;
    }
};
