"""
Query Validator
---------------
Validates SQL queries by test-executing them via icap-postgres-mcp.

If the first execution fails (syntax/semantic error), an LLM sub-agent
analyses the error and attempts to fix the SQL. This is retried up to
`max_attempts` times (default 3).

Usage:
    from backend.services.studio.query_validator import query_validator

    fixed_sql, is_valid, error_log = await query_validator.validate_and_fix(
        sql=raw_sql,
        schema_metadata=workspace.schema_metadata,
    )
"""

import json
import logging
import re
from typing import Any, Dict, List, Optional, Tuple

import httpx

from backend.config import settings
from backend.services.studio.agent_builder_mcp_client import agent_builder_mcp_client

logger = logging.getLogger(__name__)

# Maximum LLM repair attempts after an initial failure
DEFAULT_MAX_ATTEMPTS = 3


class QueryValidator:
    """
    Validates SQL and applies LLM-based auto-repair on failure.

    Validation flow:
      1. Test-execute via icap-postgres-mcp (LIMIT 1)
      2. If success → return (sql, True, [])
      3. If failure → call LLM sub-agent to fix the SQL
      4. Repeat from step 1 up to max_attempts times
      5. Return final SQL, validity flag, and error log
    """

    def __init__(
        self,
        litellm_proxy_url: Optional[str] = None,
        litellm_key: Optional[str] = None,
        model: Optional[str] = None,
    ) -> None:
        self.litellm_proxy_url = litellm_proxy_url or getattr(
            settings, "litellm_proxy_url", None
        )
        self.litellm_key = litellm_key or getattr(settings, "litellm_master_key", None)
        self.model = model or getattr(settings, "openai_model", "gpt-4o-mini")

    # ──────────────────────────────────────────────────────────────────────────
    # Public API
    # ──────────────────────────────────────────────────────────────────────────

    async def validate_and_fix(
        self,
        sql: str,
        schema_metadata: Dict[str, Any],
        max_attempts: int = DEFAULT_MAX_ATTEMPTS,
    ) -> Tuple[str, bool, List[str]]:
        """
        Validate SQL by test-executing via icap-postgres-mcp.
        On failure, invoke LLM sub-agent to repair. Retry up to max_attempts.

        Returns:
            (final_sql, is_valid, error_log)
            - final_sql:  Last (possibly fixed) SQL string
            - is_valid:   True if SQL eventually passed validation
            - error_log:  List of error messages encountered
        """
        error_log: List[str] = []
        current_sql = sql.strip()

        for attempt in range(1, max_attempts + 1):
            is_ok, error_msg = await agent_builder_mcp_client.validate_sql(current_sql)

            if is_ok:
                if attempt > 1:
                    logger.info(
                        f"QueryValidator: SQL passed validation on attempt {attempt}"
                    )
                else:
                    logger.info("QueryValidator: SQL passed validation on first attempt")
                return current_sql, True, error_log

            error_log.append(f"Attempt {attempt}: {error_msg}")
            logger.warning(
                f"QueryValidator: attempt {attempt} failed — {error_msg[:200]}"
            )

            if attempt < max_attempts:
                logger.info(f"QueryValidator: calling LLM to fix SQL (attempt {attempt})")
                try:
                    current_sql = await self._fix_sql_with_llm(
                        sql=current_sql,
                        error=error_msg or "Unknown error",
                        schema_metadata=schema_metadata,
                        attempt=attempt,
                    )
                except Exception as fix_err:
                    logger.error(f"QueryValidator: LLM fix failed: {fix_err}")
                    error_log.append(f"LLM fix attempt {attempt} failed: {fix_err}")

        logger.warning(
            f"QueryValidator: SQL failed after {max_attempts} attempts. "
            f"Returning last SQL (unvalidated)."
        )
        return current_sql, False, error_log

    # ──────────────────────────────────────────────────────────────────────────
    # LLM repair sub-agent
    # ──────────────────────────────────────────────────────────────────────────

    async def _fix_sql_with_llm(
        self,
        sql: str,
        error: str,
        schema_metadata: Dict[str, Any],
        attempt: int,
    ) -> str:
        """
        Send the failing SQL + error message + schema summary to an LLM.
        Ask it to return a corrected SQL that maintains the original intent.

        Returns the corrected SQL string.
        """
        schema_summary = self._build_schema_summary(schema_metadata)

        system_prompt = (
            "You are a SQL debugging specialist for a PostgreSQL business intelligence platform.\n"
            "Your task is to fix a failing SQL query given the error message and available schema.\n\n"
            "Rules:\n"
            "1. Only modify what is necessary to fix the error\n"
            "2. Preserve the original business intent of the query\n"
            "3. Only use views listed in the schema — never reference raw tables\n"
            "4. Keep LIMIT 10 in the query\n"
            "5. Exclude UUID, JSONB, bytea columns from SELECT\n"
            "6. Use proper JOIN syntax with explicit ON conditions\n"
            "7. Return ONLY the corrected SQL, nothing else — no explanation, no markdown code blocks\n"
        )

        user_message = (
            f"FAILING SQL (attempt {attempt}):\n```sql\n{sql}\n```\n\n"
            f"ERROR MESSAGE:\n{error}\n\n"
            f"AVAILABLE SCHEMA (views only):\n{schema_summary}\n\n"
            f"Please return the corrected SQL that fixes the error while preserving business intent."
        )

        corrected = await self._call_llm(system_prompt, user_message)

        # Strip markdown code block wrappers if present
        corrected = re.sub(r"^```(?:sql)?\s*", "", corrected.strip(), flags=re.IGNORECASE)
        corrected = re.sub(r"\s*```$", "", corrected.strip())
        corrected = corrected.strip()

        if corrected and corrected.upper().startswith("SELECT"):
            logger.info(f"QueryValidator: LLM returned fixed SQL ({len(corrected)} chars)")
            return corrected

        logger.warning("QueryValidator: LLM response was not valid SQL, keeping original")
        return sql

    # ──────────────────────────────────────────────────────────────────────────
    # LLM call
    # ──────────────────────────────────────────────────────────────────────────

    async def _call_llm(self, system_prompt: str, user_message: str) -> str:
        """
        Call the LLM via LiteLLM proxy (or direct OpenAI if proxy unavailable).
        Returns the assistant's response text.
        """
        base_url = self.litellm_proxy_url or "https://api.openai.com/v1"
        api_key = self.litellm_key or getattr(settings, "openai_api_key", "")

        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message},
            ],
            "temperature": 0.1,  # Low temperature for deterministic SQL fixes
            "max_tokens": 1000,
        }

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                resp = await client.post(
                    f"{base_url}/chat/completions",
                    json=payload,
                    headers={
                        "Authorization": f"Bearer {api_key}",
                        "Content-Type": "application/json",
                    },
                )
                resp.raise_for_status()
                data = resp.json()
                return data["choices"][0]["message"]["content"].strip()
        except Exception as exc:
            logger.error(f"QueryValidator LLM call failed: {exc}")
            raise

    # ──────────────────────────────────────────────────────────────────────────
    # Schema summary for LLM context
    # ──────────────────────────────────────────────────────────────────────────

    @staticmethod
    def _build_schema_summary(schema_metadata: Dict[str, Any]) -> str:
        """
        Build a compact schema summary string for LLM context.
        Only includes views (not tables), column names, and types.
        """
        views = schema_metadata.get("views", {})
        if not views:
            return "No views available in schema."

        lines: List[str] = ["Available views (use only these in queries):"]
        for view_name, view_info in list(views.items())[:20]:  # Cap at 20 views
            cols = view_info.get("columns", {})
            if not cols:
                lines.append(f"  • {view_name} (no column info)")
                continue
            col_summaries = []
            for col_name, col_info in list(cols.items())[:15]:  # Cap at 15 cols per view
                if isinstance(col_info, dict):
                    col_type = col_info.get("type", "unknown")
                elif isinstance(col_info, str):
                    col_type = col_info
                else:
                    col_type = "unknown"
                col_summaries.append(f"{col_name} ({col_type})")
            lines.append(f"  • {view_name}: {', '.join(col_summaries)}")

        return "\n".join(lines)


# ─────────────────────────────────────────────────────────────────────────────
# Singleton instance — imported by agent builder services
# ─────────────────────────────────────────────────────────────────────────────

query_validator = QueryValidator()
