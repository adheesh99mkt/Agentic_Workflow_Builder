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

export interface SchemaMetadata {
    tables: Record<string, TableMetadata>;
}

export interface SchemaResponse {
    version: number;
    schema_metadata: SchemaMetadata;
}
