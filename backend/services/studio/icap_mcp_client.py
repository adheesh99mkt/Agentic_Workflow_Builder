"""
ICAP MCP Client Service
-----------------------
Provides two integration points for agent creation and execution:

1. generate_sql()   — calls icap-mcp's /api.chatbot/generate-sql/
                      to produce SQL from natural-language intent using view schema.

2. execute_sql()    — calls icap-postgres-mcp's execute_sql MCP tool
                      to run SQL and return structured rows/columns.

Both methods have graceful error propagation so callers can fall back to the
direct DB adapter when the MCP services are unavailable.
"""

import ast
import json
import logging
import time
from typing import Any, Dict, List

import httpx

from backend.config import settings

logger = logging.getLogger(__name__)


class IcapMcpClient:
    def __init__(self, icap_mcp_url: str, postgres_mcp_url: str) -> None:
        # icap-mcp REST API  (e.g. http://localhost:8001)
        self.icap_mcp_url = icap_mcp_url.rstrip("/")
        # icap-postgres-mcp SSE endpoint (e.g. http://localhost:8080/api.mcp/sse)
        self.postgres_mcp_url = postgres_mcp_url

    # ─────────────────────────────────────────────────────────────────────────
    # SQL GENERATION via icap-mcp
    # ─────────────────────────────────────────────────────────────────────────

    async def generate_sql(
        self,
        query: str,
        tenant_id: str,
        views: Dict[str, Any],
    ) -> str:
        """
        Call icap-mcp POST /api.chatbot/generate-sql/ with the agent intent and
        view schema from the workspace's configured DB.

        Returns a plain SQL SELECT string.
        Raises on network/HTTP errors — caller should catch and fall back.
        """
        url = f"{self.icap_mcp_url}/api.chatbot/generate-sql/"
        payload = {
            "query": query,
            "tenant_id": str(tenant_id),
            "views": views,
        }
        async with httpx.AsyncClient(timeout=60.0) as client:
            resp = await client.post(url, json=payload)
            resp.raise_for_status()
            data = resp.json()
            sql = data.get("sql", "").strip()
            if not sql:
                raise ValueError("icap-mcp returned empty SQL")
            logger.info(f"icap-mcp generated SQL ({len(sql)} chars) for query: {query[:60]}…")
            return sql

    # ─────────────────────────────────────────────────────────────────────────
    # SQL EXECUTION via icap-postgres-mcp (MCP SSE protocol)
    # ─────────────────────────────────────────────────────────────────────────

    async def execute_sql(self, sql: str) -> Dict[str, Any]:
        """
        Call icap-postgres-mcp's execute_sql MCP tool via SSE transport.

        Returns:
            {
                "columns": ["col1", "col2", ...],
                "rows":    [["v1", "v2"], ...],
                "row_count": int,
            }
        Raises on connection/protocol errors — caller should fall back.
        """
        try:
            from mcp import ClientSession
            from mcp.client.sse import sse_client
        except ImportError as exc:
            raise RuntimeError(
                "The 'mcp' package is required for icap-postgres-mcp integration. "
                "Add 'mcp>=1.0.0' to requirements.txt and reinstall."
            ) from exc

        start = time.time()
        async with sse_client(url=self.postgres_mcp_url) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                tool_result = await session.call_tool("execute_sql", {"sql": sql})

        elapsed_ms = int((time.time() - start) * 1000)

        raw_text = ""
        if tool_result.content:
            raw_text = tool_result.content[0].text if hasattr(tool_result.content[0], "text") else str(tool_result.content[0])

        rows_list = self._parse_mcp_rows(raw_text)
        columns: List[str] = list(rows_list[0].keys()) if rows_list else []
        row_values: List[List[Any]] = [list(r.values()) for r in rows_list]

        logger.info(
            f"icap-postgres-mcp executed SQL in {elapsed_ms}ms — "
            f"{len(row_values)} rows, {len(columns)} columns"
        )
        return {
            "columns": columns,
            "rows": row_values,
            "row_count": len(row_values),
        }

    # ─────────────────────────────────────────────────────────────────────────
    # Helpers
    # ─────────────────────────────────────────────────────────────────────────

    @staticmethod
    def _parse_mcp_rows(text: str) -> List[Dict[str, Any]]:
        """
        Parse the text response from icap-postgres-mcp's execute_sql tool.
        The tool returns a Python list-of-dicts representation as a string.
        Attempts JSON first, then ast.literal_eval as fallback.
        """
        text = text.strip()
        if not text or text in ("None", "No results", "[]"):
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
        logger.warning(f"Could not parse MCP execute_sql response: {text[:200]}")
        return []


# ─────────────────────────────────────────────────────────────────────────────
# Singleton instance — imported by agent modules
# ─────────────────────────────────────────────────────────────────────────────

icap_mcp_client = IcapMcpClient(
    icap_mcp_url=getattr(settings, "icap_mcp_url", "http://localhost:8001"),
    postgres_mcp_url=getattr(settings, "icap_postgres_mcp_url", "http://localhost:8080/api.mcp/sse"),
)
