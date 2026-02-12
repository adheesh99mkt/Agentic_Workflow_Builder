"""
MCP Storage Layer
Provides abstraction for storing and retrieving schema graphs, agent memories, and query embeddings.
Supports vector similarity search for cross-session learning.

Architecture:
- Schema graphs stored as compressed semantic summaries
- Agent execution patterns stored with embeddings
- Query history with similarity search
- Relationship reinforcement tracking

Storage Backend: File-based with future support for vector databases (Pinecone, Weaviate, etc.)
"""

import json
import logging
import hashlib
from typing import Dict, Any, List, Optional, Tuple
from pathlib import Path
from datetime import datetime
import numpy as np
from config import settings

logger = logging.getLogger(__name__)


class MCPStorage:
    """
    MCP (Model Context Protocol) Storage abstraction.
    Manages schema graphs, agent memories, and query embeddings.
    """

    def __init__(self, storage_path: str = None):
        """
        Initialize MCP storage.

        Args:
            storage_path: Base path for MCP storage (defaults to settings.MCP_STORAGE_PATH)
        """
        self.storage_path = Path(storage_path or getattr(settings, 'MCP_STORAGE_PATH', '/data/mcp'))
        self.enabled = getattr(settings, 'MCP_ENABLED', False)

        # Create storage directories
        self.schema_graphs_path = self.storage_path / 'schema_graphs'
        self.agent_memory_path = self.storage_path / 'agent_memory'
        self.query_embeddings_path = self.storage_path / 'query_embeddings'

        if self.enabled:
            self._initialize_storage()

    def _initialize_storage(self):
        """Create storage directories if they don't exist."""
        try:
            self.schema_graphs_path.mkdir(parents=True, exist_ok=True)
            self.agent_memory_path.mkdir(parents=True, exist_ok=True)
            self.query_embeddings_path.mkdir(parents=True, exist_ok=True)
            logger.info(f"MCP storage initialized at {self.storage_path}")
        except Exception as e:
            logger.error(f"Failed to initialize MCP storage: {e}")
            self.enabled = False

    # ============================================================
    # SCHEMA GRAPH STORAGE
    # ============================================================

    async def store_schema_graph(
        self,
        tenant_id: str,
        schema_metadata: Dict[str, Any],
        compressed_schema: Dict[str, Any]
    ) -> str:
        """
        Store semantic schema graph for a tenant.

        Args:
            tenant_id: Tenant UUID
            schema_metadata: Full schema metadata
            compressed_schema: Token-optimized schema summary

        Returns:
            Storage key (hash of schema)
        """
        if not self.enabled:
            logger.warning("MCP storage is disabled")
            return ""

        try:
            # Generate storage key from schema hash
            schema_hash = self._hash_schema(compressed_schema)
            storage_key = f"{tenant_id}_{schema_hash}"

            # Prepare storage object
            schema_graph = {
                "tenant_id": tenant_id,
                "schema_hash": schema_hash,
                "compressed_schema": compressed_schema,
                "entity_count": len(compressed_schema.get('entities', [])),
                "relationship_count": len(compressed_schema.get('relationships', [])),
                "stored_at": datetime.utcnow().isoformat(),
                "version": "1.0"
            }

            # Store to file
            file_path = self.schema_graphs_path / f"{storage_key}.json"
            with open(file_path, 'w') as f:
                json.dump(schema_graph, f, indent=2)

            logger.info(f"Stored schema graph for tenant {tenant_id}: {schema_hash}")
            return storage_key

        except Exception as e:
            logger.error(f"Failed to store schema graph: {e}")
            return ""

    async def retrieve_schema_graph(self, tenant_id: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve the most recent schema graph for a tenant.

        Args:
            tenant_id: Tenant UUID

        Returns:
            Schema graph dict or None if not found
        """
        if not self.enabled:
            return None

        try:
            # Find most recent schema file for tenant
            tenant_files = list(self.schema_graphs_path.glob(f"{tenant_id}_*.json"))
            if not tenant_files:
                return None

            # Sort by modification time (most recent first)
            tenant_files.sort(key=lambda p: p.stat().st_mtime, reverse=True)
            latest_file = tenant_files[0]

            # Load and return
            with open(latest_file, 'r') as f:
                return json.load(f)

        except Exception as e:
            logger.error(f"Failed to retrieve schema graph: {e}")
            return None

    # ============================================================
    # AGENT MEMORY STORAGE
    # ============================================================

    async def store_agent_memory(
        self,
        agent_id: str,
        execution_id: str,
        intent: str,
        sql_query: str,
        success: bool,
        metadata: Dict[str, Any] = None
    ) -> str:
        """
        Store agent execution memory for learning.

        Args:
            agent_id: Agent UUID
            execution_id: Execution UUID
            intent: Natural language intent
            sql_query: Generated SQL query
            success: Whether execution succeeded
            metadata: Additional metadata (token count, execution time, etc.)

        Returns:
            Memory ID
        """
        if not self.enabled:
            return ""

        try:
            memory_id = f"{agent_id}_{execution_id}"

            memory = {
                "memory_id": memory_id,
                "agent_id": agent_id,
                "execution_id": execution_id,
                "intent": intent,
                "sql_query": sql_query,
                "success": success,
                "metadata": metadata or {},
                "stored_at": datetime.utcnow().isoformat()
            }

            # Store to file
            file_path = self.agent_memory_path / f"{memory_id}.json"
            with open(file_path, 'w') as f:
                json.dump(memory, f, indent=2)

            logger.info(f"Stored agent memory: {memory_id}")
            return memory_id

        except Exception as e:
            logger.error(f"Failed to store agent memory: {e}")
            return ""

    async def retrieve_agent_memories(
        self,
        agent_id: str,
        limit: int = 10,
        success_only: bool = True
    ) -> List[Dict[str, Any]]:
        """
        Retrieve past execution memories for an agent.

        Args:
            agent_id: Agent UUID
            limit: Maximum number of memories to return
            success_only: Only return successful executions

        Returns:
            List of memory dicts
        """
        if not self.enabled:
            return []

        try:
            # Find all memory files for agent
            agent_files = list(self.agent_memory_path.glob(f"{agent_id}_*.json"))

            memories = []
            for file_path in agent_files:
                with open(file_path, 'r') as f:
                    memory = json.load(f)
                    if not success_only or memory.get('success'):
                        memories.append(memory)

            # Sort by stored_at (most recent first)
            memories.sort(key=lambda m: m.get('stored_at', ''), reverse=True)

            return memories[:limit]

        except Exception as e:
            logger.error(f"Failed to retrieve agent memories: {e}")
            return []

    # ============================================================
    # QUERY EMBEDDINGS (Placeholder for future vector DB)
    # ============================================================

    async def store_query_embedding(
        self,
        tenant_id: str,
        intent: str,
        sql_query: str,
        embedding: List[float],
        success: bool = True
    ) -> str:
        """
        Store query with embedding for similarity search.

        Args:
            tenant_id: Tenant UUID
            intent: Natural language intent
            sql_query: Generated SQL
            embedding: Vector embedding of intent
            success: Whether query succeeded

        Returns:
            Query ID
        """
        if not self.enabled:
            return ""

        try:
            query_id = hashlib.md5(f"{tenant_id}_{intent}".encode()).hexdigest()

            query_data = {
                "query_id": query_id,
                "tenant_id": tenant_id,
                "intent": intent,
                "sql_query": sql_query,
                "embedding": embedding,
                "success": success,
                "stored_at": datetime.utcnow().isoformat()
            }

            file_path = self.query_embeddings_path / f"{query_id}.json"
            with open(file_path, 'w') as f:
                json.dump(query_data, f, indent=2)

            logger.info(f"Stored query embedding: {query_id}")
            return query_id

        except Exception as e:
            logger.error(f"Failed to store query embedding: {e}")
            return ""

    async def search_similar_queries(
        self,
        tenant_id: str,
        query_embedding: List[float],
        threshold: float = 0.90,
        limit: int = 5
    ) -> List[Tuple[Dict[str, Any], float]]:
        """
        Search for similar queries using cosine similarity.

        Args:
            tenant_id: Tenant UUID
            query_embedding: Vector embedding to search for
            threshold: Minimum similarity score (0.0-1.0)
            limit: Maximum results to return

        Returns:
            List of (query_data, similarity_score) tuples
        """
        if not self.enabled:
            return []

        try:
            # Load all query embeddings for tenant
            tenant_files = list(self.query_embeddings_path.glob(f"*.json"))

            results = []
            query_vector = np.array(query_embedding)

            for file_path in tenant_files:
                with open(file_path, 'r') as f:
                    query_data = json.load(f)

                    # Skip if different tenant
                    if query_data.get('tenant_id') != tenant_id:
                        continue

                    # Skip if query failed
                    if not query_data.get('success'):
                        continue

                    # Calculate cosine similarity
                    stored_vector = np.array(query_data.get('embedding', []))
                    if len(stored_vector) == 0:
                        continue

                    similarity = self._cosine_similarity(query_vector, stored_vector)

                    if similarity >= threshold:
                        results.append((query_data, float(similarity)))

            # Sort by similarity (highest first)
            results.sort(key=lambda x: x[1], reverse=True)

            return results[:limit]

        except Exception as e:
            logger.error(f"Failed to search similar queries: {e}")
            return []

    # ============================================================
    # HELPER METHODS
    # ============================================================

    def _hash_schema(self, schema: Dict[str, Any]) -> str:
        """Generate hash for schema (for versioning and caching)."""
        schema_str = json.dumps(schema, sort_keys=True)
        return hashlib.md5(schema_str.encode()).hexdigest()[:16]

    def _cosine_similarity(self, vec1: np.ndarray, vec2: np.ndarray) -> float:
        """Calculate cosine similarity between two vectors."""
        if len(vec1) != len(vec2):
            return 0.0

        dot_product = np.dot(vec1, vec2)
        norm1 = np.linalg.norm(vec1)
        norm2 = np.linalg.norm(vec2)

        if norm1 == 0 or norm2 == 0:
            return 0.0

        return dot_product / (norm1 * norm2)

    async def clear_tenant_data(self, tenant_id: str):
        """
        Clear all MCP data for a tenant (for testing or data removal).

        Args:
            tenant_id: Tenant UUID
        """
        if not self.enabled:
            return

        try:
            # Clear schema graphs
            for file_path in self.schema_graphs_path.glob(f"{tenant_id}_*.json"):
                file_path.unlink()

            # Clear agent memories
            for file_path in self.agent_memory_path.glob(f"{tenant_id}_*.json"):
                file_path.unlink()

            # Clear query embeddings (need to read to check tenant_id)
            for file_path in self.query_embeddings_path.glob("*.json"):
                with open(file_path, 'r') as f:
                    data = json.load(f)
                    if data.get('tenant_id') == tenant_id:
                        file_path.unlink()

            logger.info(f"Cleared MCP data for tenant {tenant_id}")

        except Exception as e:
            logger.error(f"Failed to clear tenant data: {e}")

    def get_stats(self) -> Dict[str, Any]:
        """Get MCP storage statistics."""
        if not self.enabled:
            return {"enabled": False}

        try:
            return {
                "enabled": True,
                "storage_path": str(self.storage_path),
                "schema_graphs_count": len(list(self.schema_graphs_path.glob("*.json"))),
                "agent_memories_count": len(list(self.agent_memory_path.glob("*.json"))),
                "query_embeddings_count": len(list(self.query_embeddings_path.glob("*.json")))
            }
        except Exception as e:
            logger.error(f"Failed to get stats: {e}")
            return {"enabled": True, "error": str(e)}


# Global MCP storage instance
mcp_storage = MCPStorage()
