"""
Schema CSV validation and normalization service
Validates uploaded schema CSVs and converts to structured JSON
"""

import csv
import io
from typing import Dict, List, Any, Optional
from pydantic import BaseModel, validator
import logging

logger = logging.getLogger(__name__)


# Required CSV columns (strict match)
REQUIRED_COLUMNS = [
    "table_name",
    "table_description",
    "column_name",
    "column_type",
    "is_primary_key",
    "is_foreign_key",
    "fk_table",
    "fk_column",
    "is_nullable",
    "json_structure",
    "column_description"
]


class ColumnSchema(BaseModel):
    """Column definition"""
    name: str
    type: str
    is_primary_key: bool
    is_foreign_key: bool
    fk_table: Optional[str] = None
    fk_column: Optional[str] = None
    is_nullable: bool
    json_structure: Optional[Dict[str, Any]] = None
    description: str


class TableSchema(BaseModel):
    """Table definition"""
    name: str
    description: str
    columns: List[ColumnSchema]
    primary_keys: List[str]
    foreign_keys: List[Dict[str, str]]


class SchemaMetadata(BaseModel):
    """Complete schema metadata"""
    tables: List[TableSchema]
    version: int = 1


class SchemaValidationError(Exception):
    """Custom exception for schema validation errors"""
    pass


class SchemaValidator:
    """
    Validates and normalizes schema CSV files
    
    Validation Rules:
    1. Header strict match with REQUIRED_COLUMNS
    2. FK integrity validation
    3. JSON structure required for json/jsonb columns
    4. No duplicate table+column combinations
    5. At least one PK per table
    6. Cross-table FK validation
    7. Reject on any failure
    """
    
    def __init__(self):
        self.tables: Dict[str, TableSchema] = {}
        self.errors: List[str] = []
    
    def validate_csv(self, csv_content: str) -> SchemaMetadata:
        """
        Validate CSV content and return normalized schema
        
        Args:
            csv_content: CSV file content as string
            
        Returns:
            SchemaMetadata object
            
        Raises:
            SchemaValidationError if validation fails
        """
        self.tables = {}
        self.errors = []
        
        try:
            # Parse CSV
            reader = csv.DictReader(io.StringIO(csv_content))
            
            # Validate header
            self._validate_header(reader.fieldnames)
            
            # Parse rows
            rows = list(reader)
            if not rows:
                raise SchemaValidationError("CSV file is empty")
            
            # Build table structures
            self._build_tables(rows)
            
            # Validate constraints
            self._validate_primary_keys()
            self._validate_foreign_keys()
            self._validate_json_columns()
            
            # Check for errors
            if self.errors:
                error_msg = "\n".join(self.errors)
                raise SchemaValidationError(f"Schema validation failed:\n{error_msg}")
            
            # Convert to SchemaMetadata
            schema = SchemaMetadata(
                tables=list(self.tables.values()),
                version=1
            )
            
            logger.info(f"Schema validated successfully: {len(self.tables)} tables")
            return schema
            
        except csv.Error as e:
            raise SchemaValidationError(f"CSV parsing error: {e}")
        except Exception as e:
            if isinstance(e, SchemaValidationError):
                raise
            raise SchemaValidationError(f"Validation error: {e}")
    
    def _validate_header(self, fieldnames: List[str]):
        """Validate CSV header matches required columns exactly"""
        if not fieldnames:
            raise SchemaValidationError("CSV header is missing")
        
        if fieldnames != REQUIRED_COLUMNS:
            missing = set(REQUIRED_COLUMNS) - set(fieldnames)
            extra = set(fieldnames) - set(REQUIRED_COLUMNS)
            
            error_parts = []
            if missing:
                error_parts.append(f"Missing columns: {missing}")
            if extra:
                error_parts.append(f"Extra columns: {extra}")
            
            raise SchemaValidationError(
                f"Header mismatch. {' '.join(error_parts)}"
            )
    
    def _build_tables(self, rows: List[Dict[str, str]]):
        """Build table structures from CSV rows"""
        seen_columns = set()
        
        for row_num, row in enumerate(rows, start=2):  # Start at 2 (header is row 1)
            table_name = row["table_name"].strip()
            column_name = row["column_name"].strip()
            
            # Check for duplicate column
            column_key = f"{table_name}.{column_name}"
            if column_key in seen_columns:
                self.errors.append(
                    f"Row {row_num}: Duplicate column '{column_key}'"
                )
                continue
            seen_columns.add(column_key)
            
            # Parse boolean fields
            is_pk = self._parse_bool(row["is_primary_key"], row_num, "is_primary_key")
            is_fk = self._parse_bool(row["is_foreign_key"], row_num, "is_foreign_key")
            is_nullable = self._parse_bool(row["is_nullable"], row_num, "is_nullable")
            
            # Parse JSON structure if present
            json_structure = None
            if row["json_structure"].strip():
                try:
                    import json
                    json_structure = json.loads(row["json_structure"])
                except json.JSONDecodeError:
                    self.errors.append(
                        f"Row {row_num}: Invalid JSON structure for '{column_key}'"
                    )
            
            # Create column
            column = ColumnSchema(
                name=column_name,
                type=row["column_type"].strip(),
                is_primary_key=is_pk,
                is_foreign_key=is_fk,
                fk_table=row["fk_table"].strip() or None,
                fk_column=row["fk_column"].strip() or None,
                is_nullable=is_nullable,
                json_structure=json_structure,
                description=row["column_description"].strip()
            )
            
            # Add to table
            if table_name not in self.tables:
                self.tables[table_name] = TableSchema(
                    name=table_name,
                    description=row["table_description"].strip(),
                    columns=[],
                    primary_keys=[],
                    foreign_keys=[]
                )
            
            self.tables[table_name].columns.append(column)
            
            # Track PKs and FKs
            if is_pk:
                self.tables[table_name].primary_keys.append(column_name)
            
            if is_fk:
                if not column.fk_table or not column.fk_column:
                    self.errors.append(
                        f"Row {row_num}: FK column '{column_key}' missing fk_table or fk_column"
                    )
                else:
                    self.tables[table_name].foreign_keys.append({
                        "column": column_name,
                        "references_table": column.fk_table,
                        "references_column": column.fk_column
                    })
    
    def _validate_primary_keys(self):
        """Ensure each table has at least one primary key"""
        for table_name, table in self.tables.items():
            if not table.primary_keys:
                self.errors.append(
                    f"Table '{table_name}' has no primary key"
                )
    
    def _validate_foreign_keys(self):
        """Validate foreign key references"""
        for table_name, table in self.tables.items():
            for fk in table.foreign_keys:
                ref_table = fk["references_table"]
                ref_column = fk["references_column"]
                
                # Check referenced table exists
                if ref_table not in self.tables:
                    self.errors.append(
                        f"Table '{table_name}': FK references non-existent table '{ref_table}'"
                    )
                    continue
                
                # Check referenced column exists
                ref_table_obj = self.tables[ref_table]
                column_names = [col.name for col in ref_table_obj.columns]
                
                if ref_column not in column_names:
                    self.errors.append(
                        f"Table '{table_name}': FK references non-existent column '{ref_table}.{ref_column}'"
                    )
    
    def _validate_json_columns(self):
        """Ensure JSON/JSONB columns have json_structure defined"""
        for table_name, table in self.tables.items():
            for column in table.columns:
                if column.type.lower() in ["json", "jsonb"]:
                    if not column.json_structure:
                        self.errors.append(
                            f"Table '{table_name}', column '{column.name}': "
                            f"JSON column missing json_structure definition"
                        )
    
    def _parse_bool(self, value: str, row_num: int, field_name: str) -> bool:
        """Parse boolean value from CSV"""
        value = value.strip().lower()
        if value in ["true", "1", "yes"]:
            return True
        elif value in ["false", "0", "no"]:
            return False
        else:
            self.errors.append(
                f"Row {row_num}: Invalid boolean value '{value}' for {field_name}"
            )
            return False


# Singleton instance
schema_validator = SchemaValidator()
