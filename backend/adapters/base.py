"""
DBReader Adapter Base Class
Interface for database query execution with security constraints
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from pydantic import BaseModel
import logging

logger = logging.getLogger(__name__)


class QueryResult(BaseModel):
    """Query execution result"""
    columns: List[str]
    rows: List[Dict[str, Any]]
    row_count: int
    execution_time_ms: int


class DBReaderConfig(BaseModel):
    """Database connection configuration"""
    host: str
    port: int
    database: str
    username: str
    password: str  # Should be encrypted in storage
    ssl_enabled: bool = False
    timeout_seconds: int = 30


class DBReaderAdapter(ABC):
    """
    Abstract base class for database readers
    
    Security Constraints:
    1. Read-only credentials
    2. Timeout enforced
    3. Max row limit enforced
    4. No DDL (CREATE, ALTER, DROP)
    5. No multi-statement execution
    6. No system table access
    7. Query must pass EXPLAIN check
    """
    
    def __init__(self, config: DBReaderConfig, max_rows: int = 10000):
        self.config = config
        self.max_rows = max_rows
        self.connection = None
    
    @abstractmethod
    async def connect(self):
        """Establish database connection"""
        pass
    
    @abstractmethod
    async def disconnect(self):
        """Close database connection"""
        pass
    
    @abstractmethod
    async def execute_query(
        self,
        sql: str,
        limit: Optional[int] = None
    ) -> QueryResult:
        """
        Execute SELECT query with security checks
        
        Args:
            sql: SQL query string
            limit: Optional row limit (overrides max_rows if smaller)
            
        Returns:
            QueryResult with columns and rows
            
        Raises:
            SecurityError if query violates constraints
            QueryError if execution fails
        """
        pass
    
    @abstractmethod
    async def explain_query(self, sql: str) -> Dict[str, Any]:
        """
        Run EXPLAIN on query to validate syntax and estimate cost
        
        Args:
            sql: SQL query string
            
        Returns:
            EXPLAIN output as dict
        """
        pass
    
    def validate_query_safety(self, sql: str):
        """
        Static SQL safety validation
        
        Checks:
        1. No DDL keywords (CREATE, ALTER, DROP, TRUNCATE)
        2. No DML keywords (INSERT, UPDATE, DELETE)
        3. No multi-statement (semicolons)
        4. No system tables/schemas
        5. Must start with SELECT
        
        Raises:
            SecurityError if query is unsafe
        """
        sql_upper = sql.strip().upper()
        
        # Must start with SELECT
        if not sql_upper.startswith("SELECT"):
            raise SecurityError("Query must start with SELECT")
        
        # Check for DDL
        ddl_keywords = ["CREATE", "ALTER", "DROP", "TRUNCATE", "RENAME"]
        for keyword in ddl_keywords:
            if keyword in sql_upper:
                raise SecurityError(f"DDL keyword '{keyword}' not allowed")
        
        # Check for DML (except SELECT)
        dml_keywords = ["INSERT", "UPDATE", "DELETE", "MERGE"]
        for keyword in dml_keywords:
            if keyword in sql_upper:
                raise SecurityError(f"DML keyword '{keyword}' not allowed")
        
        # Check for multi-statement
        if ";" in sql.strip().rstrip(";"):
            raise SecurityError("Multi-statement queries not allowed")
        
        # Check for system tables (database-specific, override in subclass)
        self._validate_no_system_tables(sql_upper)
    
    def _validate_no_system_tables(self, sql_upper: str):
        """Override in subclass to check for system tables"""
        pass


class SecurityError(Exception):
    """Raised when query violates security constraints"""
    pass


class QueryError(Exception):
    """Raised when query execution fails"""
    pass
