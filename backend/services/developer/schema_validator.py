"""
Schema Validator Service
Validates workspace-uploaded schema CSVs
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

class SchemaValidatorService:
    def __init__(self):
        self.required_columns = [
            "table_name", "column_name", "data_type", 
            "is_nullable", "is_primary_key", "is_foreign_key"
        ]
        
        self.valid_data_types = [
            "uuid", "varchar", "text", "integer", "bigint", 
            "decimal", "numeric", "boolean", "timestamp", "date", "jsonb"
        ]

    """
    CSV logic commented out in favor of Direct Introspection
    
    def validate_csv(self, csv_content: str) -> SchemaMetadata:
        ... (previous code) ...
    """

    def _normalize_to_json(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Convert flat DataFrame to structured metadata JSON
        """
        tables = {}
        
        for index, row in df.iterrows():
            try:
                tbl = row['table_name']
                if pd.isna(tbl): continue
                
                if tbl not in tables:
                    tables[tbl] = {
                        "description": "",
                        "columns": {}
                    }
                
                col_name = str(row['column_name'])
                tables[tbl]["columns"][col_name] = {
                    "type": str(row['data_type']).lower(),
                    "nullable": str(row['is_nullable']).upper() == 'YES',
                    "primary_key": str(row['is_primary_key']).upper() == 'YES',
                    "foreign_key": {
                        "is_fk": str(row['is_foreign_key']).upper() == 'YES',
                        "target_table": row.get('references_table') if not pd.isna(row.get('references_table')) else None,
                        "target_column": row.get('references_column') if not pd.isna(row.get('references_column')) else None
                    },
                    "description": row.get('description') if not pd.isna(row.get('description')) else ""
                }
            except Exception as e:
                logger.error(f"Failed to normalize row {index}: {e}, row: {row.to_dict()}")
                continue
                
        return tables

        # Create instance
schema_validator_service = SchemaValidatorService()
