"""
PostgreSQL DBReader Implementation
Secure read-only query execution for PostgreSQL databases with caching support
"""

import asyncpg
import time
from typing import List, Dict, Any, Optional
from backend.adapters.base import (
    DBReaderAdapter,
    DBReaderConfig,
    QueryResult,
    SecurityError,
    QueryError
)
from backend.services.shared.result_cache import result_cache_service
import logging

logger = logging.getLogger(__name__)


class PostgresReader(DBReaderAdapter):
    """
    PostgreSQL implementation of DBReader
    
    Security Features:
    - Read-only transaction mode
    - Statement timeout
    - Row limit enforcement
    - System schema blocking (pg_catalog, information_schema)
    - EXPLAIN validation before execution
    """
    
    def __init__(self, config: DBReaderConfig, max_rows: int = 10000):
        super().__init__(config, max_rows)
        self.pool: Optional[asyncpg.Pool] = None
    
    async def connect(self):
        """Establish connection pool"""
        try:
            self.pool = await asyncpg.create_pool(
                host=self.config.host,
                port=self.config.port,
                database=self.config.database,
                user=self.config.username,
                password=self.config.password,
                ssl=self.config.ssl_enabled,
                command_timeout=self.config.timeout_seconds,
                min_size=1,
                max_size=5
            )
            logger.info(f"Connected to PostgreSQL: {self.config.database}")
        except Exception as e:
            logger.error(f"Failed to connect to PostgreSQL: {e}")
            raise QueryError(f"Connection failed: {e}")
    
    async def disconnect(self):
        """Close connection pool"""
        if self.pool:
            await self.pool.close()
            logger.info("PostgreSQL connection closed")
    
    async def execute_query(
        self,
        sql: str,
        limit: Optional[int] = None,
        workspace_id: Optional[str] = None,
        db_config: Optional[Dict[str, Any]] = None
    ) -> QueryResult:
        """
        Execute SELECT query with security checks and caching

        Steps:
        1. Check result cache (if workspace_id and db_config provided)
        2. Validate query safety (static checks)
        3. Run EXPLAIN to validate syntax
        4. Apply row limit
        5. Execute in read-only transaction
        6. Store results in cache
        7. Return results
        """
        # Check cache first if caching is enabled
        if workspace_id and db_config:
            try:
                cached_result = await result_cache_service.get_cached_result(
                    workspace_id, sql, db_config
                )
                if cached_result:
                    logger.info(f"Returning cached result for query (workspace={workspace_id})")
                    data = cached_result.get('data', [])
                    columns = list(data[0].keys()) if data else []
                    return QueryResult(
                        columns=columns,
                        rows=data,
                        row_count=len(data),
                        execution_time_ms=0  # Cached result
                    )
            except Exception as e:
                logger.warning(f"Cache lookup failed, executing query: {e}")

        # Validate safety
        self.validate_query_safety(sql)
        
        # Run EXPLAIN first
        await self.explain_query(sql)
        
        # Apply limit
        effective_limit = min(limit or self.max_rows, self.max_rows)
        sql_with_limit = self._apply_limit(sql, effective_limit)
        
        # Execute query
        start_time = time.time()
        
        try:
            async with self.pool.acquire() as conn:
                # Set read-only mode
                await conn.execute("SET TRANSACTION READ ONLY")
                
                # Execute query
                rows = await conn.fetch(sql_with_limit)
                
                # Convert to dict
                columns = list(rows[0].keys()) if rows else []
                row_dicts = [dict(row) for row in rows]
                
                execution_time_ms = int((time.time() - start_time) * 1000)
                
                result = QueryResult(
                    columns=columns,
                    rows=row_dicts,
                    row_count=len(row_dicts),
                    execution_time_ms=execution_time_ms
                )

                logger.info(
                    f"Query executed: {len(row_dicts)} rows, "
                    f"{execution_time_ms}ms"
                )

                # Store result in cache for future use
                if workspace_id and db_config:
                    try:
                        await result_cache_service.store_result(
                            workspace_id, sql, db_config, row_dicts
                        )
                    except Exception as e:
                        logger.warning(f"Failed to cache query result: {e}")

                return result
                
        except asyncpg.QueryCanceledError:
            raise QueryError("Query timeout exceeded")
        except asyncpg.PostgresError as e:
            logger.error(f"PostgreSQL error: {e}")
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
                explain_sql = f"EXPLAIN (FORMAT JSON) {sql}"
                result = await conn.fetchval(explain_sql)
                
                logger.debug(f"EXPLAIN result: {result}")
                return result[0] if result else {}
                
        except asyncpg.PostgresError as e:
            logger.error(f"EXPLAIN failed: {e}")
            raise QueryError(f"Query validation failed: {e}")
    
    def _validate_no_system_tables(self, sql_upper: str):
        """
        Block access to PostgreSQL system schemas
        """
        system_schemas = [
            "PG_CATALOG",
            "INFORMATION_SCHEMA",
            "PG_TOAST",
            "PG_TEMP"
        ]
        
        for schema in system_schemas:
            if schema in sql_upper:
                raise SecurityError(
                    f"Access to system schema '{schema}' not allowed"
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
