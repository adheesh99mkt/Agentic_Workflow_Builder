"""
Schema Intelligence Service
The backbone of the platform - converts raw database schemas into semantic intelligence.

Stages (from architecture plan):
1. DB Scanner (Postgres/MySQL/etc.)
2. Type normalization
3. Relationship inference (even without FK constraints)
4. Semantic tagging
5. Schema graph building
6. Admin override system
7. Confidence scoring
8. Schema compression for AI

CRITICAL RULE: Never send raw schema to LLM. Always send semantic summary.
"""

from typing import Dict, Any, List, Optional, Tuple
from difflib import SequenceMatcher
import re
import logging

logger = logging.getLogger(__name__)

# Semantic role patterns for entity (table) classification
ENTITY_ROLE_PATTERNS = {
    "customer": ["customer", "client", "buyer", "account", "contact", "person", "member"],
    "order": ["order", "purchase", "transaction", "sale", "booking"],
    "product": ["product", "item", "sku", "article", "good", "merchandise", "service"],
    "invoice": ["invoice", "bill", "receipt", "statement", "charge"],
    "payment": ["payment", "pay", "remittance", "settlement", "disbursement"],
    "vendor": ["vendor", "supplier", "provider", "manufacturer"],
    "employee": ["employee", "staff", "worker", "personnel", "user"],
    "category": ["category", "type", "classification", "group", "segment"],
    "inventory": ["inventory", "stock", "warehouse", "supply"],
    "shipping": ["shipping", "shipment", "delivery", "logistics", "freight"],
}

# Data role patterns for column classification
DATA_ROLE_PATTERNS = {
    "identifier": {
        "name_patterns": ["id", "uuid", "code", "number", "no", "key"],
        "type_patterns": ["uuid", "serial", "bigserial", "integer"]
    },
    "measure": {
        "name_patterns": ["amount", "total", "price", "cost", "revenue", "profit", "value", "quantity", "qty", "count", "rate", "percentage", "balance", "fee", "tax", "discount"],
        "type_patterns": ["numeric", "decimal", "float", "double", "money", "real"]
    },
    "dimension": {
        "name_patterns": ["type", "category", "status", "name", "label", "code", "group", "segment", "class", "kind", "level"],
        "type_patterns": ["varchar", "character varying", "text", "char"]
    },
    "timestamp": {
        "name_patterns": ["date", "time", "created", "updated", "modified", "at", "timestamp", "when", "period"],
        "type_patterns": ["timestamp", "date", "datetime", "time"]
    },
    "flag": {
        "name_patterns": ["is_", "has_", "can_", "active", "enabled", "deleted", "visible", "verified"],
        "type_patterns": ["boolean", "bool"]
    },
    "description": {
        "name_patterns": ["description", "desc", "note", "comment", "remark", "details", "bio", "summary"],
        "type_patterns": ["text"]
    }
}


class SchemaIntelligenceService:
    """
    Converts raw database schemas into semantic intelligence.

    This is the backbone of the platform. It ensures:
    - LLM never sees raw schema
    - All interactions use semantic summaries
    - Token usage is optimized
    - Confidence scores drive decision-making
    """

    def __init__(self):
        self.entity_patterns = ENTITY_ROLE_PATTERNS
        self.data_role_patterns = DATA_ROLE_PATTERNS

    def process_schema(self, raw_schema: Dict[str, Any]) -> Dict[str, Any]:
        """
        Main processing pipeline.

        Input: Raw schema from introspection
        Output: Semantic schema with entities, attributes, relationships, and confidence scores

        Pipeline:
        1. Normalize types
        2. Tag entities (tables)
        3. Tag attributes (columns)
        4. Infer relationships
        5. Build compressed schema for AI
        6. Compute confidence scores
        """
        logger.info("Processing schema through intelligence pipeline")

        tables = raw_schema.get("tables", {})
        if not tables:
            return {"entities": [], "relationships": [], "compressed_schema": "", "overall_confidence": 0.0}

        # Step 1 & 2: Process entities
        entities = []
        for table_name, table_info in tables.items():
            entity = self._process_entity(table_name, table_info)
            entities.append(entity)

        # Step 3: Infer relationships
        relationships = self._infer_relationships(entities, raw_schema)

        # Step 4: Build compressed schema
        compressed = self._compress_schema(entities, relationships)

        # Step 5: Overall confidence
        entity_confidences = [e["confidence_score"] for e in entities]
        overall_confidence = sum(entity_confidences) / len(entity_confidences) if entity_confidences else 0.0

        result = {
            "entities": entities,
            "relationships": relationships,
            "compressed_schema": compressed,
            "overall_confidence": round(overall_confidence, 3),
            "statistics": {
                "total_entities": len(entities),
                "total_relationships": len(relationships),
                "inferred_relationships": sum(1 for r in relationships if r["is_inferred"]),
                "explicit_relationships": sum(1 for r in relationships if not r["is_inferred"]),
                "avg_entity_confidence": round(overall_confidence, 3)
            }
        }

        logger.info(
            f"Schema processed: {len(entities)} entities, {len(relationships)} relationships, "
            f"confidence={overall_confidence:.2f}"
        )

        return result

    def _process_entity(self, table_name: str, table_info: Dict[str, Any]) -> Dict[str, Any]:
        """Process a single table into a semantic entity."""
        # Detect canonical role
        canonical_role, role_confidence = self._detect_entity_role(table_name)

        # Process columns (attributes)
        columns = table_info.get("columns", {})
        attributes = []
        for col_name, col_info in columns.items():
            attr = self._process_attribute(col_name, col_info)
            attributes.append(attr)

        # Compute entity confidence (average of role confidence and attribute confidences)
        attr_confidences = [a["confidence_score"] for a in attributes]
        avg_attr_confidence = sum(attr_confidences) / len(attr_confidences) if attr_confidences else 0.5
        entity_confidence = (role_confidence * 0.4 + avg_attr_confidence * 0.6)

        # Generate semantic label
        semantic_label = self._generate_semantic_label(table_name, canonical_role)

        return {
            "entity_name": table_name,
            "canonical_role": canonical_role,
            "semantic_label": semantic_label,
            "confidence_score": round(entity_confidence, 3),
            "attributes": attributes,
            "attribute_count": len(attributes),
            "has_primary_key": any(a.get("is_primary_key") for a in attributes),
            "has_timestamps": any(a.get("data_role") == "timestamp" for a in attributes)
        }

    def _process_attribute(self, col_name: str, col_info: Any) -> Dict[str, Any]:
        """Process a single column into a semantic attribute."""
        if isinstance(col_info, dict):
            data_type = col_info.get("type", "unknown")
            is_pk = col_info.get("primary_key", False)
            is_nullable = col_info.get("nullable", True)
            fk_info = col_info.get("foreign_key")
        else:
            data_type = str(col_info) if col_info else "unknown"
            is_pk = False
            is_nullable = True
            fk_info = None

        # Normalize type
        normalized_type = self._normalize_type(data_type)

        # Detect data role
        data_role, role_confidence = self._detect_data_role(col_name, normalized_type)

        # Generate semantic label
        semantic_label = self._generate_column_label(col_name)

        return {
            "column_name": col_name,
            "data_type": data_type,
            "normalized_type": normalized_type,
            "semantic_label": semantic_label,
            "data_role": data_role,
            "confidence_score": round(role_confidence, 3),
            "is_primary_key": is_pk,
            "is_nullable": is_nullable,
            "has_foreign_key": fk_info is not None,
            "foreign_key": fk_info
        }

    def _detect_entity_role(self, table_name: str) -> Tuple[str, float]:
        """Detect the canonical business role of a table."""
        table_lower = table_name.lower().replace("_", " ").replace("-", " ")

        best_role = "unknown"
        best_score = 0.0

        for role, patterns in self.entity_patterns.items():
            for pattern in patterns:
                if pattern in table_lower:
                    # Exact substring match
                    score = 0.9
                    if table_lower == pattern or table_lower == pattern + "s":
                        score = 1.0
                    if score > best_score:
                        best_score = score
                        best_role = role

            # Fuzzy match if no exact match
            if best_score < 0.7:
                for pattern in patterns:
                    similarity = SequenceMatcher(None, table_lower, pattern).ratio()
                    if similarity > 0.6 and similarity > best_score:
                        best_score = similarity * 0.8
                        best_role = role

        return best_role, best_score if best_score > 0 else 0.3

    def _detect_data_role(self, col_name: str, normalized_type: str) -> Tuple[str, float]:
        """Detect the semantic role of a column."""
        col_lower = col_name.lower()

        best_role = "unknown"
        best_score = 0.0

        for role, patterns in self.data_role_patterns.items():
            name_patterns = patterns.get("name_patterns", [])
            type_patterns = patterns.get("type_patterns", [])

            # Check name patterns
            name_score = 0.0
            for pattern in name_patterns:
                if pattern in col_lower:
                    name_score = 0.8
                    if col_lower == pattern or col_lower.endswith(f"_{pattern}") or col_lower.startswith(f"{pattern}_"):
                        name_score = 0.95
                    break

            # Check type patterns
            type_score = 0.0
            for pattern in type_patterns:
                if pattern in normalized_type.lower():
                    type_score = 0.6
                    break

            # Combined score
            combined = max(name_score, type_score)
            if name_score > 0 and type_score > 0:
                combined = name_score * 0.7 + type_score * 0.3

            if combined > best_score:
                best_score = combined
                best_role = role

        return best_role, best_score if best_score > 0 else 0.2

    def _normalize_type(self, data_type: str) -> str:
        """Normalize database type to a canonical form."""
        type_lower = data_type.lower()

        type_map = {
            "character varying": "varchar",
            "timestamp without time zone": "timestamp",
            "timestamp with time zone": "timestamptz",
            "double precision": "float",
            "bigint": "integer",
            "smallint": "integer",
            "boolean": "boolean",
            "jsonb": "json",
            "json": "json",
            "text": "text",
            "uuid": "uuid",
            "numeric": "decimal",
            "real": "float",
            "serial": "integer",
            "bigserial": "integer",
            "bytea": "binary",
            "inet": "network",
            "cidr": "network"
        }

        for pattern, normalized in type_map.items():
            if pattern in type_lower:
                return normalized

        return type_lower

    def _generate_semantic_label(self, table_name: str, canonical_role: str) -> str:
        """Generate a human-readable label for a table."""
        # Convert snake_case to Title Case
        words = table_name.replace("_", " ").replace("-", " ").strip()
        label = " ".join(word.capitalize() for word in words.split())

        if canonical_role and canonical_role != "unknown":
            return f"{label} ({canonical_role.capitalize()})"
        return label

    def _generate_column_label(self, col_name: str) -> str:
        """Generate a human-readable label for a column."""
        words = col_name.replace("_", " ").replace("-", " ").strip()
        return " ".join(word.capitalize() for word in words.split())

    def _infer_relationships(
        self,
        entities: List[Dict[str, Any]],
        raw_schema: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """
        Infer relationships between entities.

        Strategies:
        1. Explicit FK constraints
        2. Column name similarity (e.g., customer_id in orders -> customers.id)
        3. ID pattern matching (e.g., <table>_id column)
        """
        relationships = []
        entity_map = {e["entity_name"]: e for e in entities}

        # Strategy 1: Explicit FKs
        for entity in entities:
            for attr in entity["attributes"]:
                if attr.get("has_foreign_key") and attr["foreign_key"]:
                    fk = attr["foreign_key"]
                    ref_table = fk.get("references_table")
                    ref_col = fk.get("references_column")

                    if ref_table and ref_table in entity_map:
                        relationships.append({
                            "source_entity": entity["entity_name"],
                            "target_entity": ref_table,
                            "source_column": attr["column_name"],
                            "target_column": ref_col or "id",
                            "relationship_type": "many_to_one",
                            "confidence_score": 1.0,
                            "is_inferred": False,
                            "inference_method": "fk_constraint"
                        })

        # Strategy 2: Name-based inference (for tables without FKs)
        existing_pairs = {
            (r["source_entity"], r["target_entity"])
            for r in relationships
        }

        for entity in entities:
            for attr in entity["attributes"]:
                if attr.get("has_foreign_key"):
                    continue  # Already handled

                col_lower = attr["column_name"].lower()

                # Pattern: <table_name>_id or <table_name>id
                for other_entity in entities:
                    if other_entity["entity_name"] == entity["entity_name"]:
                        continue

                    other_name = other_entity["entity_name"].lower()
                    pair = (entity["entity_name"], other_entity["entity_name"])
                    reverse_pair = (other_entity["entity_name"], entity["entity_name"])

                    if pair in existing_pairs or reverse_pair in existing_pairs:
                        continue

                    # Check patterns
                    patterns = [
                        f"{other_name}_id",
                        f"{other_name}id",
                        f"fk_{other_name}",
                        f"{other_name}_key",
                    ]

                    # Also check singular form
                    if other_name.endswith("s"):
                        singular = other_name[:-1]
                        patterns.extend([
                            f"{singular}_id",
                            f"{singular}id",
                        ])

                    if col_lower in patterns:
                        confidence = 0.85 if "_id" in col_lower else 0.70

                        relationships.append({
                            "source_entity": entity["entity_name"],
                            "target_entity": other_entity["entity_name"],
                            "source_column": attr["column_name"],
                            "target_column": "id",
                            "relationship_type": "many_to_one",
                            "confidence_score": confidence,
                            "is_inferred": True,
                            "inference_method": "name_similarity"
                        })
                        existing_pairs.add(pair)

        return relationships

    def _compress_schema(
        self,
        entities: List[Dict[str, Any]],
        relationships: List[Dict[str, Any]]
    ) -> str:
        """
        Create a compressed, token-optimized schema summary for LLM consumption.

        This is what gets sent to the LLM instead of raw schema.
        Optimized to minimize tokens while preserving essential information.
        """
        lines = []

        # Entities with semantic labels
        for entity in entities:
            role_tag = f"[{entity['canonical_role']}]" if entity['canonical_role'] != "unknown" else ""
            line = f"# {entity['semantic_label']} {role_tag}"

            # Key attributes only
            key_attrs = []
            for attr in entity["attributes"]:
                role_marker = ""
                if attr["is_primary_key"]:
                    role_marker = "PK"
                elif attr.get("has_foreign_key"):
                    role_marker = "FK"
                elif attr["data_role"] == "measure":
                    role_marker = "M"  # Measure
                elif attr["data_role"] == "dimension":
                    role_marker = "D"  # Dimension
                elif attr["data_role"] == "timestamp":
                    role_marker = "T"  # Timestamp

                if role_marker:
                    key_attrs.append(f"{attr['column_name']}:{attr['normalized_type']}({role_marker})")
                else:
                    key_attrs.append(f"{attr['column_name']}:{attr['normalized_type']}")

            line += f"\n  Cols: {', '.join(key_attrs)}"
            lines.append(line)

        # Relationships
        if relationships:
            lines.append("\n# Relationships")
            for rel in relationships:
                confidence_tag = f"[{rel['confidence_score']:.0%}]"
                inferred_tag = " (inferred)" if rel["is_inferred"] else ""
                lines.append(
                    f"  {rel['source_entity']}.{rel['source_column']} -> "
                    f"{rel['target_entity']}.{rel['target_column']} "
                    f"{confidence_tag}{inferred_tag}"
                )

        return "\n".join(lines)

    def get_relevant_entities(
        self,
        processed_schema: Dict[str, Any],
        user_input: str,
        max_entities: int = 10
    ) -> Dict[str, Any]:
        """
        Filter schema to only entities relevant to the user's request.
        Further reduces token usage.
        """
        entities = processed_schema.get("entities", [])
        relationships = processed_schema.get("relationships", [])
        user_lower = user_input.lower()

        # Score entities by relevance
        scored = []
        for entity in entities:
            score = 0

            # Check entity name
            if entity["entity_name"].lower() in user_lower:
                score += 10

            # Check canonical role
            if entity["canonical_role"] in user_lower:
                score += 8

            # Check attribute names
            for attr in entity["attributes"]:
                if attr["column_name"].lower() in user_lower:
                    score += 3

            # Check semantic label words
            for word in entity["semantic_label"].lower().split():
                if word in user_lower:
                    score += 2

            scored.append((entity, score))

        # Sort by score and take top N
        scored.sort(key=lambda x: x[1], reverse=True)
        relevant = [e for e, s in scored[:max_entities] if s > 0]

        # If nothing matched, return all (fallback)
        if not relevant:
            relevant = entities[:max_entities]

        # Include entities connected via relationships
        relevant_names = {e["entity_name"] for e in relevant}
        for rel in relationships:
            if rel["source_entity"] in relevant_names and rel["target_entity"] not in relevant_names:
                target = next((e for e in entities if e["entity_name"] == rel["target_entity"]), None)
                if target:
                    relevant.append(target)
                    relevant_names.add(target["entity_name"])

        # Filter relationships
        relevant_rels = [
            r for r in relationships
            if r["source_entity"] in relevant_names and r["target_entity"] in relevant_names
        ]

        # Recompress
        compressed = self._compress_schema(relevant, relevant_rels)

        return {
            "entities": relevant,
            "relationships": relevant_rels,
            "compressed_schema": compressed,
            "filtered_count": len(relevant),
            "total_count": len(entities)
        }


# Singleton
_instance = None


def get_schema_intelligence() -> SchemaIntelligenceService:
    """Get the global schema intelligence service instance."""
    global _instance
    if _instance is None:
        _instance = SchemaIntelligenceService()
    return _instance
