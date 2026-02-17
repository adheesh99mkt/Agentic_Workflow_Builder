"""
MySQL DBReader Implementation
Secure read-only query execution for MySQL databases
"""

import aiomysql
import time
from typing import List, Dict, Any, Optional
from backend.adapters.base import (
    DBReaderAdapter,
    DBReaderConfig,
    QueryResult,
    SecurityError,
    QueryError
)
import logging

logger = logging.getLogger(__name__)


class MySQLReader(DBReaderAdapter):
    """
    MySQL implementation of DBReader
    
    Security Features:
    - Read-only transaction mode
    - Statement timeout
    - Row limit enforcement
    - System schema blocking (mysql, information_schema, performance_schema)
    - Query validation before execution
    """
    
    def __init__(self, config: DBReaderConfig, max_rows: int = 10000):
        super().__init__(config, max_rows)
        self.pool: Optional[aiomysql.Pool] = None
    
    async def connect(self):
        """Establish connection pool"""
        try:
            self.pool = await aiomysql.create_pool(
                host=self.config.host,
                port=self.config.port,
                user=self.config.username,
                password=self.config.password,
                db=self.config.database,
                minsize=1,
                maxsize=5,
                autocommit=False,
                connect_timeout=self.config.timeout_seconds
            )
            logger.info(f"Connected to MySQL: {self.config.database}")
        except Exception as e:
            logger.error(f"Failed to connect to MySQL: {e}")
            raise QueryError(f"Connection failed: {e}")
    
    async def disconnect(self):
        """Close connection pool"""
        if self.pool:
            self.pool.close()
            await self.pool.wait_closed()
            logger.info("MySQL connection closed")
    
    async def execute_query(
        self,
        sql: str,
        limit: Optional[int] = None
    ) -> QueryResult:
        """
        Execute SELECT query with security checks
        
        Steps:
        1. Validate query safety (static checks)
        2. Apply row limit
        3. Execute in read-only transaction
        4. Return results
        """
        # Validate safety
        self.validate_query_safety(sql)
        
        # Apply limit
        effective_limit = min(limit or self.max_rows, self.max_rows)
        sql_with_limit = self._apply_limit(sql, effective_limit)
        
        # Execute query
        start_time = time.time()
        
        try:
            async with self.pool.acquire() as conn:
                async with conn.cursor(aiomysql.DictCursor) as cursor:
                    # Set read-only mode
                    await cursor.execute("SET SESSION TRANSACTION READ ONLY")
                    
                    # Set timeout (milliseconds)
                    timeout_ms = self.config.timeout_seconds * 1000
                    await cursor.execute(f"SET SESSION max_execution_time = {timeout_ms}")
                    
                    # Execute query
                    await cursor.execute(sql_with_limit)
                    
                    # Fetch results
                    rows = await cursor.fetchall()
                    
                    # Get column names
                    columns = [desc[0] for desc in cursor.description] if cursor.description else []
                    
                    execution_time_ms = int((time.time() - start_time) * 1000)
                    
                    result = QueryResult(
                        columns=columns,
                        rows=rows,
                        row_count=len(rows),
                        execution_time_ms=execution_time_ms
                    )
                    
                    logger.info(
                        f"Query executed: {len(rows)} rows, "
                        f"{execution_time_ms}ms"
                    )
                    
                    return result
                    
        except aiomysql.OperationalError as e:
            if "max_execution_time" in str(e).lower():
                raise QueryError("Query timeout exceeded")
            logger.error(f"MySQL operational error: {e}")
            raise QueryError(f"Query execution failed: {e}")
        except aiomysql.Error as e:
            logger.error(f"MySQL error: {e}")
            raise QueryError(f"Query execution failed: {e}")
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
            raise QueryError(f"Execution error: {e}")
    
    async def explain_query(self, sql: str) -> Dict[str, Any]:
        """
        Run EXPLAIN to validate query syntax and get execution plan
        """
        try:
            async with self.pool.acquire() as conn:
                async with conn.cursor(aiomysql.DictCursor) as cursor:
                    explain_sql = f"EXPLAIN {sql}"
                    await cursor.execute(explain_sql)
                    result = await cursor.fetchone()
                    
                    logger.debug(f"EXPLAIN result: {result}")
                    return result or {}
                    
        except aiomysql.Error as e:
            logger.error(f"EXPLAIN failed: {e}")
            raise QueryError(f"Query validation failed: {e}")
    
    def _validate_no_system_tables(self, sql_upper: str):
        """
        Block access to MySQL system schemas
        """
        system_schemas = [
            "MYSQL.",
            "INFORMATION_SCHEMA.",
            "PERFORMANCE_SCHEMA.",
            "SYS."
        ]
        
        for schema in system_schemas:
            if schema in sql_upper:
                raise SecurityError(
                    f"Access to system schema '{schema.rstrip('.')}' not allowed"
                )
    
    def _apply_limit(self, sql: str, limit: int) -> str:
        """
        Apply LIMIT clause to query if not already present
        """
        sql_upper = sql.strip().upper()
        
        # Check if LIMIT already exists
        if "LIMIT" in sql_upper:
            # Extract existing limit
            import re
            match = re.search(r'LIMIT\s+(\d+)', sql_upper)
            if match:
                existing_limit = int(match.group(1))
                if existing_limit <= limit:
                    return sql  # Keep existing limit
                else:
                    # Replace with smaller limit
                    return re.sub(
                        r'LIMIT\s+\d+',
                        f'LIMIT {limit}',
                        sql,
                        flags=re.IGNORECASE
                    )
        
        # Add LIMIT clause
        return f"{sql.rstrip(';')} LIMIT {limit}"
