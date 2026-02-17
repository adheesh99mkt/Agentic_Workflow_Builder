/* eslint-disable @typescript-eslint/no-explicit-any */
import api from '../api';

// ========== Types ==========

export interface SemanticEntity {
    table_name: string;
    canonical_role: string;
    confidence: number;
    attributes: SemanticAttribute[];
}

export interface SemanticAttribute {
    column_name: string;
    data_type: string;
    data_role: string;
    is_primary_key: boolean;
    is_foreign_key: boolean;
    fk_target?: string;
    confidence: number;
}

export interface SchemaRelationship {
    from_table: string;
    from_column: string;
    to_table: string;
    to_column: string;
    relationship_type: string;
    inference_method: string;
    confidence: number;
}

export interface ProcessSchemaResponse {
    entities: SemanticEntity[];
    relationships: SchemaRelationship[];
    compressed_schema: string;
    overall_confidence: number;
    statistics: {
        total_entities: number;
        total_attributes: number;
        total_relationships: number;
        explicit_relationships: number;
        inferred_relationships: number;
    };
}

export interface RelevantSchemaRequest {
    user_input: string;
    max_entities?: number;
}

export interface RelevantSchemaResponse {
    entities: SemanticEntity[];
    relationships: SchemaRelationship[];
    compressed_schema: string;
    filtered_count: number;
    total_count: number;
}

export interface EntitiesListResponse {
    entities: SemanticEntity[];
    total: number;
    overall_confidence: number;
}

export interface RelationshipsListResponse {
    relationships: SchemaRelationship[];
    total: number;
    statistics: Record<string, any>;
}

export interface CompressedSchemaResponse {
    compressed_schema: string;
    token_estimate: number;
    entity_count: number;
    relationship_count: number;
}

export interface SchemaOverrideRequest {
    entity_or_attribute_id: string;
    override_type: string;
    override_definition: Record<string, any>;
}

export interface SchemaOverrideResponse {
    id: string;
    message: string;
}

// ========== Service ==========

export const schemaIntelligenceService = {
    /**
     * Process the workspace's raw schema through the full Schema Intelligence pipeline.
     * Pipeline: Type normalization → Semantic entity tagging → Attribute tagging →
     * Relationship inference → Schema compression → Confidence scoring.
     * Raw schema is NEVER sent to LLM — only the compressed semantic version.
     */
    processSchema: async (): Promise<ProcessSchemaResponse> => {
        const { data } = await api.post<ProcessSchemaResponse>('/developer/schema-intelligence/process');
        return data;
    },

    /**
     * Get only schema entities relevant to a user's request.
     * Reduces token usage by filtering to tables matching the user's intent.
     */
    getRelevantSchema: async (request: RelevantSchemaRequest): Promise<RelevantSchemaResponse> => {
        const { data } = await api.post<RelevantSchemaResponse>('/developer/schema-intelligence/relevant', request);
        return data;
    },

    /**
     * List all semantic entities (tables) for the current workspace's schema.
     */
    listEntities: async (): Promise<EntitiesListResponse> => {
        const { data } = await api.get<EntitiesListResponse>('/developer/schema-intelligence/entities');
        return data;
    },

    /**
     * List all inferred and explicit relationships for the workspace's schema.
     */
    listRelationships: async (): Promise<RelationshipsListResponse> => {
        const { data } = await api.get<RelationshipsListResponse>('/developer/schema-intelligence/relationships');
        return data;
    },

    /**
     * Get the token-optimized compressed schema summary.
     * This is what builders send to LLM instead of raw schema.
     */
    getCompressedSchema: async (): Promise<CompressedSchemaResponse> => {
        const { data } = await api.get<CompressedSchemaResponse>('/developer/schema-intelligence/compressed');
        return data;
    },

    /**
     * Create a manual schema override (admin only).
     * Allows admins to correct inferred entity labels, relationships, etc.
     */
    createOverride: async (request: SchemaOverrideRequest): Promise<SchemaOverrideResponse> => {
        const { data } = await api.post<SchemaOverrideResponse>('/developer/schema-intelligence/overrides', request);
        return data;
    }
};
