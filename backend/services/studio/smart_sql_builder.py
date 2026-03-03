"""
Smart SQL Builder
-----------------
Builds intelligent, well-joined SQL queries from workspace schema metadata.

Given a user intent and view schema, this builder:
  1. Picks the most semantically relevant "main" view
  2. Detects UUID FK columns (col ends with _id, type=uuid)
  3. Finds related views by matching the stripped entity name
  4. Builds a LEFT JOIN query with explicit, user-friendly columns
  5. Formats timestamps/dates for human readability
  6. Enforces strict LIMIT 10

UUID FK Detection Example:
  Main view: icap_invoice_full
  Column: document_id (uuid) → strips '_id' → 'document'
  Finds view: icap_document_full (contains 'document')
  Adds: LEFT JOIN icap_document_full d ON d.id = m.document_id

Usage:
    from backend.services.studio.smart_sql_builder import SmartSqlBuilder

    builder = SmartSqlBuilder()
    result = builder.build("I want an invoice report", schema_metadata)
    sql = result["sql"]
"""

import logging
import re
from typing import Any, Dict, List, Optional, Tuple

logger = logging.getLogger(__name__)

# Hard limit — all queries must LIMIT to this
QUERY_LIMIT = 10

# Column types that should never appear in user output
NON_DISPLAY_TYPES = {"uuid", "jsonb", "json", "bytea"}

# Timestamp variants → TO_CHAR with datetime format
TIMESTAMP_TYPES = {
    "timestamp",
    "timestamptz",
    "timestamp without time zone",
    "timestamp with time zone",
    "datetime",
}

# Date-only → TO_CHAR with date format
DATE_TYPES = {"date"}

# Patterns for columns that are internal/system fields
_INTERNAL_PATTERNS = [
    r"^id$",
    r"_id$",
    r"^tenant_",
    r"^workspace_",
    r"^created_by$",
    r"^updated_by$",
    r"^deleted_by$",
    r"^deleted_at$",
    r"^is_deleted$",
    r"^is_active$",
]

# Column name keywords that indicate a human-readable label (preferred in JOINs)
LABEL_KEYWORDS = (
    "name",
    "title",
    "label",
    "description",
    "code",
    "number",
    "ref",
    "type",
    "status",
    "email",
)

# Max number of JOINs to add (prevents overly complex queries)
MAX_JOINS = 3


class SmartSqlBuilder:
    """
    Builds intelligent JOINed SQL from workspace schema views and user intent.

    All queries:
    - Use explicit column lists (no SELECT *)
    - Format timestamps and dates for human readability
    - Exclude UUID, JSONB, bytea, internal ID columns
    - LEFT JOIN related views when UUID FK columns are detected
    - Strictly limited to QUERY_LIMIT rows
    """

    def build(self, user_input: str, schema_metadata: Dict[str, Any]) -> Dict[str, Any]:
        """
        Build a smart SQL query from user intent and schema metadata.

        Args:
            user_input:       Natural language user request
            schema_metadata:  Workspace schema dict with 'views' key

        Returns:
            {
                "sql":          Complete SQL string with LIMIT
                "main_view":    Name of the primary view
                "joined_views": List of view names that were JOINed
                "columns_used": Human-readable column names in the SELECT
                "join_count":   Number of JOINs added
                "success":      True if a real query was built
            }
        """
        views: Dict[str, Any] = schema_metadata.get("views", {})
        if not views:
            logger.warning("SmartSqlBuilder: no views in schema_metadata")
            return self._empty_result()

        # Step 1: Pick the most relevant main view
        main_view = self._pick_main_view(user_input, views)
        logger.info(f"SmartSqlBuilder: main view = '{main_view}'")

        # Step 2: Find UUID FK columns → JOIN targets
        join_targets = self._find_join_targets(main_view, views)
        if join_targets:
            joined_names = [jt["view"] for jt in join_targets]
            logger.info(f"SmartSqlBuilder: will JOIN {joined_names}")

        # Step 3: Build SELECT column list
        select_parts, columns_used = self._build_select_columns(
            main_view, join_targets, views
        )

        # Step 4: Build JOIN clauses
        join_clauses = self._build_join_clauses(main_view, join_targets, views)

        # Step 5: Assemble final SQL
        sql = self._assemble_sql(main_view, select_parts, join_clauses)

        logger.info(
            f"SmartSqlBuilder: built SQL for '{main_view}' with "
            f"{len(join_clauses)} joins, {len(columns_used)} columns"
        )

        return {
            "sql": sql,
            "main_view": main_view,
            "joined_views": [jt["view"] for jt in join_targets],
            "columns_used": columns_used,
            "join_count": len(join_clauses),
            "success": True,
        }

    # ──────────────────────────────────────────────────────────────────────────
    # Step 1: View selection
    # ──────────────────────────────────────────────────────────────────────────

    def _pick_main_view(self, user_input: str, views: Dict[str, Any]) -> str:
        """
        Score each view by keyword overlap with the user input.
        Returns the highest-scoring view name.
        """
        user_words = {
            w.lower()
            for w in re.split(r"\W+", user_input)
            if len(w) > 2
        }

        best_view = next(iter(views))
        best_score = -1

        for view_name, view_info in views.items():
            score = 0
            vn_lower = view_name.lower()

            # View name word match (strong signal)
            for word in user_words:
                if word in vn_lower:
                    score += 3

            # Column name match (weaker signal)
            for col_name in view_info.get("columns", {}):
                for word in user_words:
                    if word in col_name.lower():
                        score += 1

            if score > best_score:
                best_score = score
                best_view = view_name

        return best_view

    # ──────────────────────────────────────────────────────────────────────────
    # Step 2: FK detection
    # ──────────────────────────────────────────────────────────────────────────

    def _find_join_targets(
        self, main_view: str, views: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """
        Scan main view columns for UUID FK patterns (_id suffix, uuid type).
        For each match, look for a view whose name contains the entity root.

        Returns list of join descriptors, capped at MAX_JOINS.
        """
        main_cols: Dict[str, Any] = views.get(main_view, {}).get("columns", {})
        join_targets: List[Dict[str, Any]] = []
        seen_views = {main_view}

        for col_name, col_info in main_cols.items():
            col_type = self._get_col_type(col_info)

            # Only UUID columns ending in _id qualify as FK
            if col_type != "uuid":
                continue
            if col_name == "id" or not col_name.endswith("_id"):
                continue

            # Strip _id to get entity name hint
            entity = re.sub(r"_id$", "", col_name.lower())

            # Search for a matching view
            matched_view = self._find_view_by_entity(entity, views, seen_views)
            if not matched_view:
                continue

            alias = f"j_{entity[:8]}"  # Short JOIN alias
            join_targets.append(
                {
                    "view": matched_view,
                    "fk_col": col_name,
                    "entity": entity,
                    "alias": alias,
                }
            )
            seen_views.add(matched_view)

            if len(join_targets) >= MAX_JOINS:
                break

        return join_targets

    def _find_view_by_entity(
        self,
        entity: str,
        views: Dict[str, Any],
        exclude: set,
    ) -> Optional[str]:
        """Find a view whose name contains the entity string."""
        # Prefer exact substring match
        for view_name in views:
            if view_name not in exclude and entity in view_name.lower():
                return view_name
        return None

    # ──────────────────────────────────────────────────────────────────────────
    # Step 3: SELECT columns
    # ──────────────────────────────────────────────────────────────────────────

    def _build_select_columns(
        self,
        main_view: str,
        join_targets: List[Dict[str, Any]],
        views: Dict[str, Any],
    ) -> Tuple[List[str], List[str]]:
        """
        Build the explicit column list for the SELECT clause.

        Main view:   include all non-UUID/JSONB columns (with timestamp formatting).
                     Skip FK uuid columns that we're joining on.
        Joined views: include up to 3 label-style columns (name, title, etc.).

        Returns (select_parts, columns_used).
        """
        select_parts: List[str] = []
        columns_used: List[str] = []

        fk_cols = {jt["fk_col"] for jt in join_targets}
        main_cols: Dict[str, Any] = views.get(main_view, {}).get("columns", {})

        for col_name, col_info in main_cols.items():
            col_type = self._get_col_type(col_info)

            # Skip non-display types entirely
            if col_type in NON_DISPLAY_TYPES:
                continue

            # Skip UUID FK columns (data comes from joined view instead)
            if col_type == "uuid" and col_name in fk_cols:
                continue

            # Skip internal system UUID columns
            if col_type == "uuid" and self._is_internal_col(col_name):
                continue

            # Format temporal types
            if col_type in TIMESTAMP_TYPES:
                select_parts.append(
                    f"TO_CHAR(m.{col_name}, 'DD-Mon-YYYY HH24:MI') AS {col_name}"
                )
            elif col_type in DATE_TYPES:
                select_parts.append(
                    f"TO_CHAR(m.{col_name}, 'DD-Mon-YYYY') AS {col_name}"
                )
            else:
                select_parts.append(f"m.{col_name}")

            columns_used.append(col_name)

        # Add label columns from joined views
        for jt in join_targets:
            j_alias = jt["alias"]
            entity = jt["entity"]
            jview_cols: Dict[str, Any] = views.get(jt["view"], {}).get("columns", {})

            label_cols = self._pick_label_columns(jview_cols, max_cols=3)

            for cn in label_cols:
                # Create alias: entity_colname (unless col already starts with entity)
                alias_name = (
                    f"{entity}_{cn}" if not cn.lower().startswith(entity[:4]) else cn
                )
                col_type = self._get_col_type(jview_cols[cn])
                if col_type in TIMESTAMP_TYPES:
                    select_parts.append(
                        f"TO_CHAR({j_alias}.{cn}, 'DD-Mon-YYYY HH24:MI') AS {alias_name}"
                    )
                elif col_type in DATE_TYPES:
                    select_parts.append(
                        f"TO_CHAR({j_alias}.{cn}, 'DD-Mon-YYYY') AS {alias_name}"
                    )
                else:
                    select_parts.append(f"{j_alias}.{cn} AS {alias_name}")
                columns_used.append(alias_name)

        return select_parts, columns_used

    def _pick_label_columns(
        self, columns: Dict[str, Any], max_cols: int = 3
    ) -> List[str]:
        """
        Pick the most human-readable columns from a view.
        Prefers columns with label keyword names; falls back to any non-internal cols.
        """
        # Priority: columns containing label keywords
        label = [
            cn
            for cn in columns
            if any(kw in cn.lower() for kw in LABEL_KEYWORDS)
            and self._get_col_type(columns[cn]) not in NON_DISPLAY_TYPES
            and not self._is_internal_col(cn)
        ]
        if label:
            return label[:max_cols]

        # Fallback: any displayable, non-internal column
        fallback = [
            cn
            for cn, ci in columns.items()
            if self._get_col_type(ci) not in NON_DISPLAY_TYPES
            and not self._is_internal_col(cn)
        ]
        return fallback[:max_cols]

    # ──────────────────────────────────────────────────────────────────────────
    # Step 4: JOIN clauses
    # ──────────────────────────────────────────────────────────────────────────

    def _build_join_clauses(
        self,
        main_view: str,
        join_targets: List[Dict[str, Any]],
        views: Dict[str, Any],
    ) -> List[str]:
        """Build LEFT JOIN ON clauses for each join target."""
        clauses: List[str] = []
        for jt in join_targets:
            jview_cols: Dict[str, Any] = views.get(jt["view"], {}).get("columns", {})
            # Find the PK of the joined view (uuid column named 'id')
            pk_col = self._find_primary_key(jview_cols)
            clause = (
                f"LEFT JOIN {jt['view']} {jt['alias']} "
                f"ON {jt['alias']}.{pk_col} = m.{jt['fk_col']}"
            )
            clauses.append(clause)
        return clauses

    def _find_primary_key(self, columns: Dict[str, Any]) -> str:
        """Find the primary key column name (uuid column named 'id')."""
        for col_name, col_info in columns.items():
            if col_name.lower() == "id" and self._get_col_type(col_info) == "uuid":
                return col_name
        # Fallback
        return "id"

    # ──────────────────────────────────────────────────────────────────────────
    # Step 5: SQL assembly
    # ──────────────────────────────────────────────────────────────────────────

    def _assemble_sql(
        self,
        main_view: str,
        select_parts: List[str],
        join_clauses: List[str],
    ) -> str:
        """Assemble the final SELECT ... FROM ... [JOIN] ... LIMIT N SQL string."""
        if select_parts:
            cols_str = ",\n    ".join(select_parts)
            sql = f"SELECT\n    {cols_str}\nFROM {main_view} m"
        else:
            # Fallback if all columns were filtered out
            logger.warning(
                f"No displayable columns found for '{main_view}' — using SELECT m.*"
            )
            sql = f"SELECT m.*\nFROM {main_view} m"

        for clause in join_clauses:
            sql += f"\n{clause}"

        sql += f"\nLIMIT {QUERY_LIMIT}"
        return sql

    # ──────────────────────────────────────────────────────────────────────────
    # Helpers
    # ──────────────────────────────────────────────────────────────────────────

    @staticmethod
    def _get_col_type(col_info: Any) -> str:
        """Extract the column type string from column metadata."""
        if isinstance(col_info, dict):
            return col_info.get("type", "").lower().strip()
        elif isinstance(col_info, str):
            return col_info.lower().strip()
        return ""

    @staticmethod
    def _is_internal_col(col_name: str) -> bool:
        """Return True if the column is an internal/system column."""
        n = col_name.lower()
        return any(re.search(p, n) for p in _INTERNAL_PATTERNS)

    @staticmethod
    def _empty_result() -> Dict[str, Any]:
        return {
            "sql": "SELECT 1 -- No schema available, please connect a database",
            "main_view": None,
            "joined_views": [],
            "columns_used": [],
            "join_count": 0,
            "success": False,
        }
