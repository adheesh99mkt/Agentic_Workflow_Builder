"""
Schema Validator Service
Validates tenant-uploaded schema CSVs
"""

import pandas as pd
import io
import json
from typing import Dict, Any, List, Tuple, Optional
import logging

logger = logging.getLogger(__name__)

class SchemaValidationError(Exception):
    """Exception raised for schema validation errors"""
    pass

class SchemaMetadata:
    """Holds normalized schema metadata"""
    def __init__(self, tables: Dict[str, Any]):
        self.tables = tables
    
    def dict(self):
        return {"tables": self.tables}

class SchemaValidator:
    REQUIRED_COLUMNS = [
        "table_name", "column_name", "data_type", 
        "is_nullable", "is_primary_key", "is_foreign_key"
    ]
    
    VALID_DATA_TYPES = [
        "uuid", "varchar", "text", "integer", "bigint", 
        "decimal", "numeric", "boolean", "timestamp", "date", "jsonb"
    ]

    def validate_csv(self, csv_content: str) -> SchemaMetadata:
        """
        Validate CSV content and return SchemaMetadata
        Raises SchemaValidationError if invalid
        """
        errors = []
        try:
            # Read CSV
            df = pd.read_csv(io.StringIO(csv_content))
            
            # 1. Header validation
            missing_cols = [col for col in self.REQUIRED_COLUMNS if col not in df.columns]
            if missing_cols:
                raise SchemaValidationError(f"Missing required columns: {', '.join(missing_cols)}")
            
            # 2. Data type validation
            invalid_types = df[~df['data_type'].str.lower().isin(self.VALID_DATA_TYPES)]
            if not invalid_types.empty:
                for _, row in invalid_types.iterrows():
                    errors.append(f"Invalid data type '{row['data_type']}' for {row['table_name']}.{row['column_name']}")
            
            # 3. FK Consistency
            fk_rows = df[df['is_foreign_key'].astype(str).str.upper() == 'YES']
            for _, row in fk_rows.iterrows():
                if pd.isna(row.get('references_table')) or pd.isna(row.get('references_column')):
                    errors.append(f"Foreign key {row['table_name']}.{row['column_name']} must specify references_table and references_column")
                else:
                    # Check if referenced table/column exists in the CSV
                    ref_exists = df[
                        (df['table_name'] == row['references_table']) & 
                        (df['column_name'] == row['references_column'])
                    ]
                    if ref_exists.empty:
                        errors.append(f"References {row['references_table']}.{row['references_column']} not found in the schema")

            # 4. PK Validation (at least one PK per table)
            tables = df['table_name'].unique()
            for table in tables:
                table_df = df[df['table_name'] == table]
                if not (table_df['is_primary_key'].astype(str).str.upper() == 'YES').any():
                    errors.append(f"Table '{table}' must have at least one primary key")

            if errors:
                raise SchemaValidationError("; ".join(errors))

            # 5. Normalize to JSON structure
            normalized_tables = self._normalize_to_json(df)
            return SchemaMetadata(normalized_tables)

        except SchemaValidationError:
            raise
        except Exception as e:
            logger.error(f"Schema validation error: {e}")
            raise SchemaValidationError(f"Failed to parse CSV: {str(e)}")

    def _normalize_to_json(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Convert flat DataFrame to structured metadata JSON
        """
        tables = {}
        
        for _, row in df.iterrows():
            tbl = row['table_name']
            if tbl not in tables:
                tables[tbl] = {
                    "description": "",
                    "columns": {}
                }
            
            tables[tbl]["columns"][row['column_name']] = {
                "type": row['data_type'],
                "nullable": str(row['is_nullable']).upper() == 'YES',
                "primary_key": str(row['is_primary_key']).upper() == 'YES',
                "foreign_key": {
                    "is_fk": str(row['is_foreign_key']).upper() == 'YES',
                    "target_table": row.get('references_table') if not pd.isna(row.get('references_table')) else None,
                    "target_column": row.get('references_column') if not pd.isna(row.get('references_column')) else None
                },
                "description": row.get('description') if not pd.isna(row.get('description')) else ""
            }
            
        return tables

# Create instance
schema_validator = SchemaValidator()
