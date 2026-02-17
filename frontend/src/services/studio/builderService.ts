import api from '../api';

// ========== Types ==========

export interface BuilderInfo {
    type: string;
    version: string;
    name: string;
    status: string;
}

export interface BuilderListResponse {
    builders: BuilderInfo[];
    total: number;
}

export interface ClassifyInstructionRequest {
    instruction: string;
    manual_selection?: string; // "report" | "analysis" | "domain"
}

export interface ClassifyInstructionResponse {
    intent_type: string;
    confidence_score: number;
    clarification_required: boolean;
    missing_info: string[];
    risk_flags: string[];
    recommended_builder: string;
    // eslint-disable-next-line @typescript-eslint/no-explicit-any
    scoring_breakdown: Record<string, any>;
    auto_proceed: boolean;
}

export interface DomainInfo {
    id: string;
    name: string;
    entities: string[];
}

export interface DomainsResponse {
    domains: DomainInfo[];
    total: number;
}

// ========== Service ==========

export const builderService = {
    /**
     * List all available builder engines
     */
    getBuilders: async (): Promise<BuilderListResponse> => {
        const { data } = await api.get<BuilderListResponse>('/studio/builders/');
        return data;
    },

    /**
     * Classify a user instruction to determine the recommended builder.
     * Implements the Hybrid Auto-Detect Mode with scoring matrix.
     */
    classifyInstruction: async (request: ClassifyInstructionRequest): Promise<ClassifyInstructionResponse> => {
        const { data } = await api.post<ClassifyInstructionResponse>('/studio/builders/classify', request);
        return data;
    },

    /**
     * List supported industry domains for the Domain Expert Builder
     */
    getDomains: async (): Promise<DomainsResponse> => {
        const { data } = await api.get<DomainsResponse>('/studio/builders/domains');
        return data;
    },

    /**
     * Get detailed info about a specific builder engine
     */
    getBuilderInfo: async (builderType: string) => {
        const { data } = await api.get(`/studio/builders/${builderType}/info`);
        return data;
    }
};
