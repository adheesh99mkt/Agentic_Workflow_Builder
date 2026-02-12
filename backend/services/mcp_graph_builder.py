"""
MCP Graph Builder
Constructs semantic schema graphs for MCP storage.
Transforms raw schema metadata into token-optimized graph representations.

Features:
- Entity graph construction with semantic labels
- Relationship graph with confidence scores
- Token compression for LLM consumption
- Graph traversal utilities
- Join path computation
"""

import logging
from typing import Dict, Any, List, Set, Tuple, Optional
from collections import defaultdict, deque

logger = logging.getLogger(__name__)


class SchemaGraph:
    """
    Represents a semantic schema graph with entities and relationships.
    Optimized for LLM token efficiency and MCP storage.
    """

    def __init__(self, tenant_id: str):
        self.tenant_id = tenant_id
        self.entities: Dict[str, Dict[str, Any]] = {}
        self.relationships: List[Dict[str, Any]] = []
        self.adjacency_list: Dict[str, List[str]] = defaultdict(list)

    def add_entity(
        self,
        entity_id: str,
        name: str,
        semantic_label: str,
        attributes: List[Dict[str, Any]],
        confidence: float = 1.0
    ):
        """Add an entity to the graph."""
        self.entities[entity_id] = {
            "id": entity_id,
            "name": name,
            "semantic_label": semantic_label,
            "attributes": attributes,
            "confidence": confidence
        }

    def add_relationship(
        self,
        source_id: str,
        target_id: str,
        relationship_type: str,
        confidence: float,
        is_inferred: bool = False
    ):
        """Add a relationship between entities."""
        relationship = {
            "source": source_id,
            "target": target_id,
            "type": relationship_type,
            "confidence": confidence,
            "is_inferred": is_inferred
        }
        self.relationships.append(relationship)

        # Update adjacency list for graph traversal
        self.adjacency_list[source_id].append(target_id)
        self.adjacency_list[target_id].append(source_id)

    def find_join_path(
        self,
        from_entity: str,
        to_entity: str,
        max_depth: int = 3
    ) -> Optional[List[str]]:
        """
        Find shortest path between two entities using BFS.

        Args:
            from_entity: Source entity ID
            to_entity: Target entity ID
            max_depth: Maximum path length

        Returns:
            List of entity IDs forming the path, or None if no path found
        """
        if from_entity not in self.entities or to_entity not in self.entities:
            return None

        if from_entity == to_entity:
            return [from_entity]

        # BFS to find shortest path
        queue = deque([(from_entity, [from_entity])])
        visited = {from_entity}

        while queue:
            current, path = queue.popleft()

            if len(path) > max_depth:
                continue

            for neighbor in self.adjacency_list[current]:
                if neighbor in visited:
                    continue

                new_path = path + [neighbor]

                if neighbor == to_entity:
                    return new_path

                visited.add(neighbor)
                queue.append((neighbor, new_path))

        return None

    def get_related_entities(
        self,
        entity_id: str,
        max_hops: int = 1
    ) -> Set[str]:
        """
        Get entities within N hops of the given entity.

        Args:
            entity_id: Starting entity ID
            max_hops: Maximum number of relationship hops

        Returns:
            Set of related entity IDs
        """
        if entity_id not in self.entities:
            return set()

        related = set()
        visited = set()
        queue = deque([(entity_id, 0)])

        while queue:
            current, depth = queue.popleft()

            if current in visited or depth > max_hops:
                continue

            visited.add(current)
            if depth > 0:  # Don't include the starting entity
                related.add(current)

            for neighbor in self.adjacency_list[current]:
                if neighbor not in visited:
                    queue.append((neighbor, depth + 1))

        return related

    def compress_for_llm(
        self,
        relevant_entities: Optional[Set[str]] = None,
        include_neighbors: bool = True
    ) -> Dict[str, Any]:
        """
        Generate token-optimized graph representation for LLM.

        Args:
            relevant_entities: Set of entity IDs to include (None = all)
            include_neighbors: Include 1-hop neighbors of relevant entities

        Returns:
            Compressed graph dict
        """
        if relevant_entities is None:
            relevant_entities = set(self.entities.keys())

        # Include neighbors if requested
        if include_neighbors:
            expanded = set(relevant_entities)
            for entity_id in relevant_entities:
                expanded.update(self.get_related_entities(entity_id, max_hops=1))
            relevant_entities = expanded

        # Filter entities
        filtered_entities = []
        for entity_id in relevant_entities:
            if entity_id in self.entities:
                entity = self.entities[entity_id]
                # Compress entity representation
                filtered_entities.append({
                    "name": entity["name"],
                    "role": entity["semantic_label"],
                    "key_attributes": [
                        {
                            "name": attr["name"],
                            "role": attr.get("data_role", "unknown")
                        }
                        for attr in entity["attributes"][:5]  # Limit to 5 key attributes
                    ]
                })

        # Filter relationships
        filtered_relationships = []
        entity_ids = {e["name"] for e in filtered_entities}

        for rel in self.relationships:
            source_name = self.entities[rel["source"]]["name"]
            target_name = self.entities[rel["target"]]["name"]

            if source_name in entity_ids and target_name in entity_ids:
                filtered_relationships.append({
                    "from": source_name,
                    "to": target_name,
                    "type": rel["type"],
                    "confidence": round(rel["confidence"], 2)
                })

        return {
            "entities": filtered_entities,
            "relationships": filtered_relationships,
            "metadata": {
                "total_entities": len(self.entities),
                "included_entities": len(filtered_entities),
                "total_relationships": len(self.relationships),
                "included_relationships": len(filtered_relationships)
            }
        }

    def to_dict(self) -> Dict[str, Any]:
        """Convert graph to dictionary for JSON serialization."""
        return {
            "tenant_id": self.tenant_id,
            "entities": self.entities,
            "relationships": self.relationships,
            "stats": {
                "entity_count": len(self.entities),
                "relationship_count": len(self.relationships)
            }
        }


class MCPGraphBuilder:
    """
    Builds semantic schema graphs from raw schema metadata.
    Integrates with SchemaIntelligenceService for semantic enrichment.
    """

    @staticmethod
    def build_from_schema(
        tenant_id: str,
        schema_metadata: Dict[str, Any]
    ) -> SchemaGraph:
        """
        Build schema graph from schema metadata.

        Args:
            tenant_id: Tenant UUID
            schema_metadata: Schema metadata from SchemaIntelligenceService

        Returns:
            SchemaGraph instance
        """
        graph = SchemaGraph(tenant_id)

        # Extract entities from schema
        entities = schema_metadata.get('entities', [])
        relationships = schema_metadata.get('relationships', [])

        # Add entities to graph
        for entity in entities:
            entity_id = entity.get('id') or entity.get('name')
            graph.add_entity(
                entity_id=entity_id,
                name=entity.get('name'),
                semantic_label=entity.get('semantic_label') or entity.get('canonical_role', 'unknown'),
                attributes=entity.get('attributes', []),
                confidence=entity.get('confidence_score', 1.0)
            )

        # Add relationships to graph
        for rel in relationships:
            source_id = rel.get('source_entity_id') or rel.get('source')
            target_id = rel.get('target_entity_id') or rel.get('target')

            if source_id and target_id:
                graph.add_relationship(
                    source_id=source_id,
                    target_id=target_id,
                    relationship_type=rel.get('relationship_type', 'related'),
                    confidence=rel.get('confidence_score', 0.5),
                    is_inferred=rel.get('is_inferred', False)
                )

        logger.info(
            f"Built schema graph for tenant {tenant_id}: "
            f"{len(graph.entities)} entities, {len(graph.relationships)} relationships"
        )

        return graph

    @staticmethod
    def filter_graph_by_intent(
        graph: SchemaGraph,
        intent: str
    ) -> Dict[str, Any]:
        """
        Filter graph to include only entities relevant to the user's intent.

        Args:
            graph: Full schema graph
            intent: Natural language user intent

        Returns:
            Compressed graph focused on relevant entities
        """
        # Extract entity mentions from intent (simple keyword matching)
        intent_lower = intent.lower()
        relevant_entities = set()

        for entity_id, entity in graph.entities.items():
            entity_name = entity["name"].lower()
            semantic_label = entity.get("semantic_label", "").lower()

            # Check if entity name or semantic label is mentioned in intent
            if entity_name in intent_lower or semantic_label in intent_lower:
                relevant_entities.add(entity_id)

            # Check if any attribute names are mentioned
            for attr in entity.get("attributes", []):
                attr_name = attr.get("name", "").lower()
                if attr_name in intent_lower:
                    relevant_entities.add(entity_id)
                    break

        # If no entities found, return all entities (conservative approach)
        if not relevant_entities:
            logger.warning(f"No relevant entities found for intent: {intent}")
            return graph.compress_for_llm()

        # Return compressed graph with relevant entities and neighbors
        return graph.compress_for_llm(
            relevant_entities=relevant_entities,
            include_neighbors=True
        )

    @staticmethod
    def compute_join_paths(
        graph: SchemaGraph,
        entity_ids: List[str]
    ) -> List[Dict[str, Any]]:
        """
        Compute join paths between multiple entities.

        Args:
            graph: Schema graph
            entity_ids: List of entity IDs to join

        Returns:
            List of join path specifications
        """
        if len(entity_ids) < 2:
            return []

        join_paths = []

        # Compute paths between consecutive entity pairs
        for i in range(len(entity_ids) - 1):
            from_entity = entity_ids[i]
            to_entity = entity_ids[i + 1]

            path = graph.find_join_path(from_entity, to_entity)

            if path:
                join_paths.append({
                    "from": graph.entities[from_entity]["name"],
                    "to": graph.entities[to_entity]["name"],
                    "path": [graph.entities[eid]["name"] for eid in path],
                    "hops": len(path) - 1
                })
            else:
                logger.warning(f"No join path found between {from_entity} and {to_entity}")

        return join_paths


# Example usage:
# graph_builder = MCPGraphBuilder()
# graph = graph_builder.build_from_schema(tenant_id, schema_metadata)
# compressed = graph_builder.filter_graph_by_intent(graph, "show total sales by product")
# await mcp_storage.store_schema_graph(tenant_id, schema_metadata, compressed)
