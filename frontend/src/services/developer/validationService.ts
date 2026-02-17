/* eslint-disable @typescript-eslint/no-explicit-any */
import api from '../api';

// ========== Types ==========

export interface ValidateSQLRequest {
    sql_query: string;
    intent?: Record<string, any>;
}

export interface ValidateSQLResponse {
    valid: boolean;
    score: number;
    pass_threshold: number;
    errors: string[];
    warnings: string[];
    dimension_scores: Record<string, number>;
    weights: Record<string, number>;
}

export interface ValidateInstructionRequest {
    instruction: string;
    builder_type?: string;
}

export interface ValidateInstructionResponse {
    intent_type: string;
    confidence_score: number;
    clarification_required: boolean;
    missing_info: string[];
    risk_flags: string[];
    recommended_builder: string;
    auto_proceed: boolean;
}

// ========== Service ==========

export const validationService = {
    /**
     * Validate a SQL query against the workspace's schema.
     * Uses the scoring matrix: schema match (30%), relationships (20%),
     * aggregations (15%), security (15%), feasibility (20%).
     * Pass threshold: 85+
     */
    validateSQL: async (request: ValidateSQLRequest): Promise<ValidateSQLResponse> => {
        const { data } = await api.post<ValidateSQLResponse>('/developer/validation/sql', request);
        return data;
    },

    /**
     * Validate a user instruction before sending to a builder.
     * Classifies intent, checks for risk flags, determines if clarification needed.
     */
    validateInstruction: async (request: ValidateInstructionRequest): Promise<ValidateInstructionResponse> => {
        const { data } = await api.post<ValidateInstructionResponse>('/developer/validation/instruction', request);
        return data;
    }
};
