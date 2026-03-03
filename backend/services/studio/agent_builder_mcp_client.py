"""
Agent Builder MCP Client
------------------------
Custom MCP client for the Agentic Workflow Builder.

Connects EXCLUSIVELY to icap-postgres-mcp (SSE transport).
Does NOT use icap-mcp for SQL generation.

Responsibilities:
  - Execute SQL queries against customer DBs via icap-postgres-mcp
  - Validate SQL by test-executing with LIMIT 1
  - Enforce strict LIMIT 10 on all production queries
  - Return clean, structured results

Usage:
    from backend.services.studio.agent_builder_mcp_client import agent_builder_mcp_client

    result = await agent_builder_mcp_client.execute_sql(sql)
    ok, err = await agent_builder_mcp_client.validate_sql(sql)
"""

import ast
import json
import logging
import re
import time
from typing import Any, Dict, List, Optional, Tuple

from backend.config import settings

logger = logging.getLogger(__name__)

# Absolute row ceiling — never return more than this
MAX_ROWS = 10


class AgentBuilderMCPClient:
    """
    Custom MCP client specifically built for the Agent Builder subsystem.

    Talks to icap-postgres-mcp via the MCP SSE protocol.
    All queries are limited to MAX_ROWS rows; queries lacking LIMIT
    have it appended automatically.
    """

    def __init__(self, postgres_mcp_url: str, timeout: float = 30.0) -> None:
        self.postgres_mcp_url = postgres_mcp_url
        self.timeout = timeout

    # ──────────────────────────────────────────────────────────────────────────
    # Public API
    # ──────────────────────────────────────────────────────────────────────────

    async def execute_sql(self, sql: str) -> Dict[str, Any]:
        """
        Execute a SQL query via icap-postgres-mcp and return structured results.

        The query is safety-checked and LIMIT is enforced before execution.

        Returns:
            {
                "columns": ["col1", "col2", ...],
                "rows":    [["v1", "v2", ...], ...],
                "row_count": int,
                "execution_time_ms": int,
            }

        Raises:
            ValueError: if the query is not a SELECT statement
            RuntimeError: if the MCP package is not installed
            Exception: propagated connection / protocol errors
        """
        sql = self._enforce_limit(sql)
        self._assert_select_only(sql)

        return await self._run_via_mcp(sql)

    async def validate_sql(self, sql: str) -> Tuple[bool, Optional[str]]:
        """
        Test-execute the SQL with LIMIT 1 to check for syntax/semantic errors.

        Returns:
            (True, None)        — query is valid
            (False, error_msg)  — query failed, error_msg contains details
        """
        test_sql = self._inject_limit(sql, 1)
        try:
            self._assert_select_only(test_sql)
            await self._run_via_mcp(test_sql)
            return True, None
        except ValueError as ve:
            return False, str(ve)
        except Exception as exc:
            return False, str(exc)

    # ──────────────────────────────────────────────────────────────────────────
    # Internal helpers
    # ──────────────────────────────────────────────────────────────────────────

    async def _run_via_mcp(self, sql: str) -> Dict[str, Any]:
        """Execute SQL via the MCP SSE client session."""
        try:
            from mcp import ClientSession
            from mcp.client.sse import sse_client
        except ImportError as exc:
            raise RuntimeError(
                "The 'mcp' package is required for icap-postgres-mcp integration. "
                "Add 'mcp>=1.0.0' to requirements.txt and reinstall."
            ) from exc

        start = time.time()

        try:
            async with sse_client(url=self.postgres_mcp_url) as (read, write):
                async with ClientSession(read, write) as session:
                    await session.initialize()
                    tool_result = await session.call_tool("execute_sql", {"sql": sql})
        except Exception as exc:
            logger.error(f"MCP execute_sql failed: {exc}  SQL: {sql[:200]}")
            raise

        elapsed_ms = int((time.time() - start) * 1000)

        raw_text = ""
        if tool_result.content:
            first = tool_result.content[0]
            raw_text = first.text if hasattr(first, "text") else str(first)

        rows_list = self._parse_mcp_rows(raw_text)
        columns: List[str] = list(rows_list[0].keys()) if rows_list else []
        row_values: List[List[Any]] = [list(r.values()) for r in rows_list]

        logger.info(
            f"AgentBuilderMCPClient: {len(row_values)} rows, "
            f"{len(columns)} cols in {elapsed_ms}ms"
        )
        return {
            "columns": columns,
            "rows": row_values,
            "row_count": len(row_values),
            "execution_time_ms": elapsed_ms,
        }

    def _enforce_limit(self, sql: str) -> str:
        """
        Ensure the query has LIMIT ≤ MAX_ROWS.
        - If no LIMIT: append LIMIT MAX_ROWS
        - If LIMIT > MAX_ROWS: replace with MAX_ROWS
        """
        sql_stripped = sql.strip().rstrip(";")
        # Check for existing LIMIT clause
        limit_match = re.search(r"\bLIMIT\s+(\d+)\b", sql_stripped, re.IGNORECASE)
        if limit_match:
            existing_limit = int(limit_match.group(1))
            if existing_limit > MAX_ROWS:
                sql_stripped = re.sub(
                    r"\bLIMIT\s+\d+\b",
                    f"LIMIT {MAX_ROWS}",
                    sql_stripped,
                    flags=re.IGNORECASE,
                )
                logger.debug(f"LIMIT reduced from {existing_limit} to {MAX_ROWS}")
        else:
            sql_stripped = f"{sql_stripped} LIMIT {MAX_ROWS}"
        return sql_stripped

    def _inject_limit(self, sql: str, limit: int) -> str:
        """Replace or add LIMIT with the given value."""
        sql_stripped = sql.strip().rstrip(";")
        if re.search(r"\bLIMIT\s+\d+\b", sql_stripped, re.IGNORECASE):
            return re.sub(
                r"\bLIMIT\s+\d+\b",
                f"LIMIT {limit}",
                sql_stripped,
                flags=re.IGNORECASE,
            )
        return f"{sql_stripped} LIMIT {limit}"

    def _assert_select_only(self, sql: str) -> None:
        """Raise ValueError if query is not a SELECT statement."""
        first_token = sql.strip().split()[0].upper() if sql.strip() else ""
        if first_token not in ("SELECT", "WITH"):
            raise ValueError(
                f"Security violation: only SELECT/WITH queries are allowed. "
                f"Got: '{first_token}'"
            )
        forbidden = re.findall(
            r"\b(INSERT|UPDATE|DELETE|DROP|CREATE|TRUNCATE|ALTER|GRANT|REVOKE|EXECUTE|EXEC)\b",
            sql,
            re.IGNORECASE,
        )
        if forbidden:
            raise ValueError(
                f"Security violation: forbidden keywords found: {forbidden}"
            )

    @staticmethod
    def _parse_mcp_rows(text: str) -> List[Dict[str, Any]]:
        """
        Parse the text response from icap-postgres-mcp's execute_sql tool.
        Attempts JSON first, then ast.literal_eval as fallback.
        """
        text = text.strip()
        if not text or text in ("None", "No results", "[]", ""):
            return []
        try:
            parsed = json.loads(text)
            if isinstance(parsed, list):
                return parsed
        except (json.JSONDecodeError, ValueError):
            pass
        try:
            parsed = ast.literal_eval(text)
            if isinstance(parsed, list):
                return parsed
        except Exception:
            pass
        logger.warning(f"Could not parse MCP execute_sql response: {text[:300]}")
        return []


# ─────────────────────────────────────────────────────────────────────────────
# Singleton instance — imported by agent builder services
# ─────────────────────────────────────────────────────────────────────────────

agent_builder_mcp_client = AgentBuilderMCPClient(
    postgres_mcp_url=getattr(
        settings,
        "icap_postgres_mcp_url",
        "http://localhost:8090/api.mcp/sse",
    ),
    timeout=30.0,
)
