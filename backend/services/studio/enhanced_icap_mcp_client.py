"""
Enhanced ICAP MCP Client
-----------------------
Improved client with better error handling, retry logic, and fallback mechanisms
"""

import asyncio
import logging
import time
from typing import Any, Dict, List, Optional
from contextlib import asynccontextmanager

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

from backend.config import settings

logger = logging.getLogger(__name__)


class EnhancedIcapMcpClient:
    """Enhanced ICAP MCP client with robust error handling"""
    
    def __init__(self, icap_mcp_url: str, postgres_mcp_url: str, timeout: float = 60.0) -> None:
        self.icap_mcp_url = icap_mcp_url.rstrip("/")
        self.postgres_mcp_url = postgres_mcp_url
        self.timeout = timeout
        self.max_retries = 3
        self.retry_delay = 1.0
        
    @asynccontextmanager
    async def _get_client(self):
        """Get HTTP client with proper configuration"""
        async with httpx.AsyncClient(
            timeout=self.timeout,
            limits=httpx.Limits(max_keepalive_connections=5, max_connections=10)
        ) as client:
            yield client
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=10),
        retry=retry_if_exception_type((httpx.NetworkError, httpx.TimeoutException))
    )
    async def generate_sql(
        self,
        query: str,
        tenant_id: str,
        views: Dict[str, Any],
        max_tokens: Optional[int] = None
    ) -> str:
        """
        Generate SQL with enhanced error handling and retry logic
        
        Args:
            query: Natural language query
            tenant_id: Tenant/workspace identifier
            views: Database schema/views information
            max_tokens: Maximum tokens for response (optional)
            
        Returns:
            Generated SQL string
            
        Raises:
            ValueError: If SQL generation fails after all retries
        """
        url = f"{self.icap_mcp_url}/api.chatbot/generate-sql/"
        payload = {
            "query": query,
            "tenant_id": str(tenant_id),
            "views": views,
        }
        
        if max_tokens:
            payload["max_tokens"] = max_tokens
            
        logger.info(f"Calling icap-mcp to generate SQL for query: {query[:50]}... with {len(views)} views")
        
        try:
            async with self._get_client() as client:
                response = await client.post(url, json=payload)
                response.raise_for_status()
                data = response.json()
                
                sql = data.get("sql", "").strip()
                logger.info(f"icap-mcp response: {sql[:80]}..." if sql else "icap-mcp returned empty response")
                
                if not sql:
                    raise ValueError("icap-mcp returned empty SQL")
                    
                logger.info(f"Successfully generated SQL ({len(sql)} chars)")
                return sql
                
        except httpx.HTTPStatusError as e:
            logger.error(f"icap-mcp HTTP error {e.response.status_code}: {e.response.text}")
            raise
        except httpx.RequestError as e:
            logger.error(f"icap-mcp request error: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error in icap-mcp call: {e}")
            raise
    
    async def generate_sql_with_fallback(
        self,
        query: str,
        tenant_id: str,
        views: Dict[str, Any],
        fallback_sql: Optional[str] = None
    ) -> str:
        """
        Generate SQL with automatic fallback to provided SQL or template.
        Any bare SELECT * result is rewritten into an explicit, user-friendly query.
        """
        logger.info(f"generate_sql_with_fallback called with query: {query[:50]}..., tenant_id: {tenant_id}, {len(views)} views")

        try:
            result = await self.generate_sql(query, tenant_id, views)
            logger.info(f"SQL generation successful: {result[:80]}...")
            # Rewrite SELECT * into explicit user-friendly columns
            result = self.rewrite_select_star_sql(result, views)
            return result
        except Exception as e:
            logger.warning(f"SQL generation failed, using fallback: {e}")

            if fallback_sql:
                logger.info("Using provided fallback SQL")
                return self.rewrite_select_star_sql(fallback_sql, views)
            else:
                fallback = self._generate_user_friendly_sql(query, views)
                logger.info(f"Generated user-friendly fallback SQL: {fallback[:80]}...")
                return fallback

    def rewrite_select_star_sql(self, sql: str, views: Dict[str, Any]) -> str:
        """
        If sql is a bare ``SELECT * FROM view_name [LIMIT N]``, rewrite it into
        an explicit user-friendly SELECT that:
          - Skips UUID / JSONB / bytea columns
          - Skips internal system columns (id, *_id, tenant_*, workspace_*, created_by …)
          - Wraps timestamp columns in TO_CHAR for human-readable format
          - Wraps date columns in TO_CHAR for human-readable format

        Returns the original SQL unchanged when it is not a simple SELECT *.
        """
        import re

        sql_stripped = sql.strip().rstrip(";")

        # Only rewrite bare: SELECT * FROM view [LIMIT N]
        # Leave joins, WHERE clauses, CTEs, subqueries alone
        match = re.match(
            r"SELECT\s+\*\s+FROM\s+(\w+)(?:\s+LIMIT\s+(\d+))?\s*$",
            sql_stripped,
            re.IGNORECASE,
        )
        if not match:
            return sql  # Complex query — leave it as-is

        view_name = match.group(1)
        limit_num = match.group(2) or "100"
        view_info = views.get(view_name) or {}
        columns_info = view_info.get("columns", {})

        if not columns_info:
            logger.warning(f"No column info for view '{view_name}' in schema — keeping SELECT *")
            return sql

        _NON_FRIENDLY_TYPES = {"uuid", "jsonb", "json", "bytea"}
        _TIMESTAMP_TYPES = {
            "timestamp", "timestamptz",
            "timestamp without time zone", "timestamp with time zone",
            "datetime",
        }
        _DATE_TYPES = {"date"}
        _INTERNAL_PATTERNS = [
            r"^id$", r"_id$", r"^tenant_", r"^workspace_",
            r"^created_by$", r"^updated_by$", r"^deleted_by$",
            r"^deleted_at$", r"^is_deleted$",
        ]

        def _is_internal_uuid_col(col_name: str, col_type: str) -> bool:
            if col_type != "uuid":
                return False
            n = col_name.lower()
            return any(re.search(p, n) for p in _INTERNAL_PATTERNS)

        select_parts: List[str] = []

        for col_name, col_info in columns_info.items():
            if isinstance(col_info, dict):
                col_type = col_info.get("type", "").lower().strip()
            elif isinstance(col_info, str):
                col_type = col_info.lower().strip()
            else:
                col_type = ""

            # Skip entirely non-display types
            if col_type in _NON_FRIENDLY_TYPES:
                continue

            # Skip internal UUID FK columns (e.g. id, tenant_id, workspace_id)
            if _is_internal_uuid_col(col_name, col_type):
                continue

            # Format temporal columns for human readability
            if col_type in _TIMESTAMP_TYPES:
                select_parts.append(
                    f"TO_CHAR({col_name}, 'DD-Mon-YYYY HH24:MI') AS {col_name}"
                )
            elif col_type in _DATE_TYPES:
                select_parts.append(
                    f"TO_CHAR({col_name}, 'DD-Mon-YYYY') AS {col_name}"
                )
            else:
                select_parts.append(col_name)

        if not select_parts:
            logger.warning(f"All columns filtered for '{view_name}' — keeping SELECT *")
            return sql

        rewritten = (
            f"SELECT {', '.join(select_parts)}\n"
            f"FROM {view_name}\n"
            f"LIMIT {limit_num}"
        )
        logger.info(
            f"Rewrote SELECT * for '{view_name}': "
            f"{len(select_parts)} user-friendly columns selected"
        )
        return rewritten

    def _generate_user_friendly_sql(self, query: str, views: Dict[str, Any]) -> str:
        """
        Generate a user-friendly SQL query when icap-mcp is unavailable.
        Uses schema metadata to build explicit column list instead of SELECT *.
        """
        logger.info(
            f"_generate_user_friendly_sql called for: {query[:50]}... "
            f"with {len(views)} views"
        )

        query_lower = query.lower()

        # Find the most relevant view
        relevant_view = None
        for view_name in views.keys():
            if view_name.lower() in query_lower:
                relevant_view = view_name
                break

        if not relevant_view:
            relevant_view = next(iter(views), None)

        if not relevant_view:
            logger.info("No views available, returning placeholder")
            return "SELECT 1 -- No schema available, please connect database"

        # Build user-friendly SQL using the rewriter
        bare_sql = f"SELECT * FROM {relevant_view} LIMIT 100"
        rewritten = self.rewrite_select_star_sql(bare_sql, views)
        logger.info(f"Generated user-friendly SQL for view '{relevant_view}'")
        return rewritten
    
    @retry(
        stop=stop_after_attempt(2),
        wait=wait_exponential(multiplier=1, min=1, max=5),
        retry=retry_if_exception_type((httpx.NetworkError, httpx.TimeoutException))
    )
    async def execute_sql(self, sql: str, max_rows: int = 1000) -> Dict[str, Any]:
        """
        Execute SQL with enhanced error handling
        
        Args:
            sql: SQL query to execute
            max_rows: Maximum number of rows to return
            
        Returns:
            Execution results with columns and rows
        """
        try:
            # Import MCP client (this will be enhanced in a real implementation)
            from mcp import ClientSession
            from mcp.client.sse import sse_client
            
            start = time.time()
            async with sse_client(url=self.postgres_mcp_url) as (read, write):
                async with ClientSession(read, write) as session:
                    await session.initialize()
                    # Add LIMIT to prevent excessive results
                    safe_sql = self._add_limit_to_sql(sql, max_rows)
                    tool_result = await session.call_tool("execute_sql", {"sql": safe_sql})
            
            elapsed_ms = int((time.time() - start) * 1000)
            
            # Parse results
            raw_text = ""
            if tool_result.content:
                raw_text = tool_result.content[0].text if hasattr(tool_result.content[0], "text") else str(tool_result.content[0])
            
            rows_list = self._parse_mcp_rows(raw_text)
            columns: List[str] = list(rows_list[0].keys()) if rows_list else []
            row_values: List[List[Any]] = [list(r.values()) for r in rows_list]
            
            logger.info(
                f"Executed SQL in {elapsed_ms}ms — "
                f"{len(row_values)} rows, {len(columns)} columns"
            )
            
            return {
                "columns": columns,
                "rows": row_values,
                "row_count": len(row_values),
                "execution_time_ms": elapsed_ms
            }
            
        except ImportError as exc:
            logger.error("MCP package not available")
            raise RuntimeError(
                "The 'mcp' package is required for icap-postgres-mcp integration. "
                "Add 'mcp>=1.0.0' to requirements.txt and reinstall."
            ) from exc
        except Exception as e:
            logger.error(f"SQL execution failed: {e}")
            raise
    
    def _add_limit_to_sql(self, sql: str, max_rows: int) -> str:
        """Add LIMIT clause to prevent excessive results"""
        sql_upper = sql.upper().strip()
        
        # Don't add LIMIT if already present
        if "LIMIT" in sql_upper:
            return sql
            
        # Don't add LIMIT to non-SELECT queries
        if not sql_upper.startswith("SELECT"):
            return sql
            
        return f"{sql.rstrip(';')} LIMIT {max_rows}"
    
    def _parse_mcp_rows(self, text: str) -> List[Dict[str, Any]]:
        """Parse MCP execute_sql response"""
        import json
        import ast
        
        text = text.strip()
        if not text or text in ("None", "No results", "[]"):
            return []
            
        # Try JSON first
        try:
            parsed = json.loads(text)
            if isinstance(parsed, list):
                return parsed
        except (json.JSONDecodeError, ValueError):
            pass
            
        # Try literal_eval as fallback
        try:
            parsed = ast.literal_eval(text)
            if isinstance(parsed, list):
                return parsed
        except Exception:
            pass
            
        logger.warning(f"Could not parse MCP response: {text[:200]}")
        return []
    
    async def health_check(self) -> Dict[str, Any]:
        """Check if icap-mcp services are available"""
        health_status = {
            "icap_mcp": False,
            "postgres_mcp": False,
            "response_time_ms": None
        }
        
        start_time = time.time()
        
        # Check icap-mcp
        try:
            async with self._get_client() as client:
                response = await client.get(f"{self.icap_mcp_url}/health", timeout=5.0)
                health_status["icap_mcp"] = response.status_code == 200
        except Exception as e:
            logger.debug(f"icap-mcp health check failed: {e}")
        
        # Check postgres-mcp (basic connectivity)
        try:
            # Simple connection test
            from mcp.client.sse import sse_client
            async with sse_client(url=self.postgres_mcp_url, timeout=5.0):
                health_status["postgres_mcp"] = True
        except Exception as e:
            logger.debug(f"postgres-mcp health check failed: {e}")
        
        health_status["response_time_ms"] = int((time.time() - start_time) * 1000)
        
        return health_status


# Singleton instance with configuration from settings
enhanced_icap_mcp_client = EnhancedIcapMcpClient(
    icap_mcp_url=getattr(settings, "icap_mcp_url", "http://localhost:8001"),
    postgres_mcp_url=getattr(settings, "icap_postgres_mcp_url", "http://localhost:8090/api.mcp/sse"),
    timeout=60.0
)