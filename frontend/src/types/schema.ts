export interface ColumnMetadata {
    type: string;
    nullable: boolean;
    primary_key: boolean;
    foreign_key: {
        is_fk: boolean;
        target_table: string | null;
        target_column: string | null;
    };
    description: string;
}

export interface TableMetadata {
    description: string;
    columns: Record<string, ColumnMetadata>;
}

export interface ViewMetadata {
    definition: string;
    based_on: string[];
    description: string;
    columns: Record<string, ColumnMetadata>;
}

export interface SchemaMetadata {
    tables?: Record<string, TableMetadata>;
    views: Record<string, ViewMetadata>;
}

export interface SchemaResponse {
    version: number;
    schema_metadata: SchemaMetadata;
}

// ========== FK Relationship Management Types ==========

export interface RelationshipItem {
    from_table: string;
    from_column: string;
    to_table: string;
    to_column: string;
    source: 'introspected' | 'user_defined';
    join_note: string;
}

export interface RelationshipCreate {
    from_table: string;
    from_column: string;
    to_table: string;
    to_column: string;
    join_note?: string;
}

// ========== Builder & Orchestration Types ==========

export type BuilderType = 'report' | 'analysis' | 'domain';

export type ValidationStatus = 'pending' | 'passed' | 'failed' | 'needs_review';

export type SeverityLevel = 'low' | 'medium' | 'high' | 'critical';

export interface ScoringBreakdown {
    schema_match: number;
    relationship_validity: number;
    aggregation_validity: number;
    security_compliance: number;
    execution_feasibility: number;
}

export interface ValidationResult {
    valid: boolean;
    score: number;
    pass_threshold: number;
    errors: string[];
    warnings: string[];
    dimension_scores: ScoringBreakdown;
    weights: ScoringBreakdown;
}

export interface ClassificationResult {
    intent_type: string;
    confidence_score: number;
    clarification_required: boolean;
    missing_info: string[];
    risk_flags: string[];
    recommended_builder: BuilderType;
    scoring_breakdown: Record<string, number>;
    auto_proceed: boolean;
}

// ========== Schema Intelligence Types ==========

export type DataRole = 'identifier' | 'measure' | 'dimension' | 'timestamp' | 'flag' | 'description' | 'unknown';

export type CanonicalRole = 'customer' | 'order' | 'product' | 'transaction' | 'user' | 'account' | 'invoice' | 'payment' | 'inventory' | 'unknown';

export type RelationshipType = 'explicit_fk' | 'inferred_name' | 'inferred_semantic';

export interface SemanticEntity {
    table_name: string;
    canonical_role: CanonicalRole | string;
    confidence: number;
    attributes: SemanticAttribute[];
}

export interface SemanticAttribute {
    column_name: string;
    data_type: string;
    data_role: DataRole;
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
    relationship_type: RelationshipType | string;
    inference_method: string;
    confidence: number;
}

export interface SchemaStatistics {
    total_entities: number;
    total_attributes: number;
    total_relationships: number;
    explicit_relationships: number;
    inferred_relationships: number;
}

// ========== Agent Workflow Types ==========

export interface AgentWorkflowData {
    agentId: string;
    agentType: 'report' | 'analysis' | 'domain_expert';
    agentSpec: object;
    subAgents?: {
        visualization?: {
            id: string;
            status: 'pending' | 'running' | 'completed' | 'failed';
            config: object;
        };
        summary?: {
            id: string;
            status: 'pending' | 'running' | 'completed' | 'failed';
            config: object;
        };
        insights?: {
            id: string;
            status: 'pending' | 'running' | 'completed' | 'failed';
            config: object;
        };
        professional?: {
            id: string;
            status: 'pending' | 'running' | 'completed' | 'failed';
            config: object;
        };
    };
    connections?: Array<{
        source: string;
        target: string;
        type: 'data_flow' | 'control_flow';
    }>;
}
