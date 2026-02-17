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
from backend.config import settings

logger = logging.getLogger(__name__)


class MCPStorageService:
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
        self.agent_workflows_path = self.storage_path / 'agent_workflows'
        self.visualization_patterns_path = self.storage_path / 'visualization_patterns'
        self.cross_agent_patterns_path = self.storage_path / 'cross_agent_patterns'

        if self.enabled:
            self._initialize_storage()

    def _initialize_storage(self):
        """Create storage directories if they don't exist."""
        try:
            self.schema_graphs_path.mkdir(parents=True, exist_ok=True)
            self.agent_memory_path.mkdir(parents=True, exist_ok=True)
            self.query_embeddings_path.mkdir(parents=True, exist_ok=True)
            self.agent_workflows_path.mkdir(parents=True, exist_ok=True)
            self.visualization_patterns_path.mkdir(parents=True, exist_ok=True)
            self.cross_agent_patterns_path.mkdir(parents=True, exist_ok=True)
            logger.info(f"MCP storage initialized at {self.storage_path}")
        except Exception as e:
            logger.error(f"Failed to initialize MCP storage: {e}")
            self.enabled = False

    # ============================================================
    # SCHEMA GRAPH STORAGE
    # ============================================================

    async def store_schema_graph(
        self,
        workspace_id: str,
        schema_metadata: Dict[str, Any],
        compressed_schema: Dict[str, Any]
    ) -> str:
        """
        Store semantic schema graph for a workspace.

        Args:
            workspace_id: workspace UUID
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
            storage_key = f"{workspace_id}_{schema_hash}"

            # Prepare storage object
            schema_graph = {
                "workspace_id": workspace_id,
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

            logger.info(f"Stored schema graph for workspace {workspace_id}: {schema_hash}")
            return storage_key

        except Exception as e:
            logger.error(f"Failed to store schema graph: {e}")
            return ""

    async def retrieve_schema_graph(self, workspace_id: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve the most recent schema graph for a workspace.

        Args:
            workspace_id: workspace UUID

        Returns:
            Schema graph dict or None if not found
        """
        if not self.enabled:
            return None

        try:
            # Find most recent schema file for workspace
            workspace_files = list(self.schema_graphs_path.glob(f"{workspace_id}_*.json"))
            if not workspace_files:
                return None

            # Sort by modification time (most recent first)
            workspace_files.sort(key=lambda p: p.stat().st_mtime, reverse=True)
            latest_file = workspace_files[0]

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
    # AGENT WORKFLOW STORAGE
    # ============================================================

    async def store_agent_workflow(
        self,
        agent_id: str,
        workspace_id: str,
        user_input: str,
        agent_type: str,
        workflow_definition: Dict[str, Any],
        success: bool = True,
        metadata: Dict[str, Any] = None
    ) -> str:
        """
        Store agent workflow for cross-session learning.

        Args:
            agent_id: Agent UUID
            workspace_id: Workspace UUID
            user_input: Original user request
            agent_type: Type of agent ('report', 'analysis', 'domain')
            workflow_definition: Complete workflow definition
            success: Whether agent creation was successful
            metadata: Additional metadata (creation time, tokens used, etc.)

        Returns:
            Workflow ID
        """
        if not self.enabled:
            return ""

        try:
            workflow_id = f"{agent_id}_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}"

            workflow_data = {
                "workflow_id": workflow_id,
                "agent_id": agent_id,
                "workspace_id": workspace_id,
                "user_input": user_input,
                "agent_type": agent_type,
                "workflow_definition": workflow_definition,
                "success": success,
                "metadata": metadata or {},
                "created_at": datetime.utcnow().isoformat()
            }

            # Store to file
            file_path = self.agent_workflows_path / f"{workflow_id}.json"
            with open(file_path, 'w') as f:
                json.dump(workflow_data, f, indent=2)

            logger.info(f"Stored agent workflow: {workflow_id} for agent {agent_id}")
            return workflow_id

        except Exception as e:
            logger.error(f"Failed to store agent workflow: {e}")
            return ""

    async def retrieve_agent_workflows(
        self,
        agent_type: str = None,
        workspace_id: str = None,
        limit: int = 10,
        success_only: bool = True
    ) -> List[Dict[str, Any]]:
        """
        Retrieve agent workflows for pattern analysis.

        Args:
            agent_type: Filter by agent type ('report', 'analysis', 'domain')
            workspace_id: Filter by workspace
            limit: Maximum number of workflows to return
            success_only: Only return successful workflows

        Returns:
            List of workflow dicts
        """
        if not self.enabled:
            return []

        try:
            workflow_files = list(self.agent_workflows_path.glob("*.json"))

            workflows = []
            for file_path in workflow_files:
                with open(file_path, 'r') as f:
                    workflow = json.load(f)
                    
                    # Apply filters
                    if agent_type and workflow.get('agent_type') != agent_type:
                        continue
                    if workspace_id and workflow.get('workspace_id') != workspace_id:
                        continue
                    if success_only and not workflow.get('success'):
                        continue
                        
                    workflows.append(workflow)

            # Sort by creation time (most recent first)
            workflows.sort(key=lambda w: w.get('created_at', ''), reverse=True)

            return workflows[:limit]

        except Exception as e:
            logger.error(f"Failed to retrieve agent workflows: {e}")
            return []

    # ============================================================
    # QUERY EMBEDDINGS (Placeholder for future vector DB)
    # ============================================================

    async def store_query_embedding(
        self,
        workspace_id: str,
        intent: str,
        sql_query: str,
        embedding: List[float],
        success: bool = True
    ) -> str:
        """
        Store query with embedding for similarity search.

        Args:
            workspace_id: workspace UUID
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
            query_id = hashlib.md5(f"{workspace_id}_{intent}".encode()).hexdigest()

            query_data = {
                "query_id": query_id,
                "workspace_id": workspace_id,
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
        workspace_id: str,
        query_embedding: List[float],
        threshold: float = 0.90,
        limit: int = 5
    ) -> List[Tuple[Dict[str, Any], float]]:
        """
        Search for similar queries using cosine similarity.

        Args:
            workspace_id: workspace UUID
            query_embedding: Vector embedding to search for
            threshold: Minimum similarity score (0.0-1.0)
            limit: Maximum results to return

        Returns:
            List of (query_data, similarity_score) tuples
        """
        if not self.enabled:
            return []

        try:
            # Load all query embeddings for workspace
            workspace_files = list(self.query_embeddings_path.glob(f"*.json"))

            results = []
            query_vector = np.array(query_embedding)

            for file_path in workspace_files:
                with open(file_path, 'r') as f:
                    query_data = json.load(f)

                    # Skip if different workspace
                    if query_data.get('workspace_id') != workspace_id:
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
    # VISUALIZATION PATTERNS STORAGE
    # ============================================================

    async def store_visualization_pattern(
        self,
        agent_id: str,
        workspace_id: str,
        agent_type: str,
        data_structure: Dict[str, Any],
        recommended_chart: str,
        success_metric: float,
        metadata: Dict[str, Any] = None
    ) -> str:
        """
        Store visualization recommendation patterns for learning.

        Args:
            agent_id: Agent UUID
            workspace_id: Workspace UUID
            agent_type: Type of agent
            data_structure: Structure of the data being visualized
            recommended_chart: Chart type that worked well
            success_metric: Success score for this visualization
            metadata: Additional metadata

        Returns:
            Pattern ID
        """
        if not self.enabled:
            return ""

        try:
            pattern_id = hashlib.md5(f"{agent_id}_{recommended_chart}_{datetime.utcnow().isoformat()}".encode()).hexdigest()[:16]

            pattern_data = {
                "pattern_id": pattern_id,
                "agent_id": agent_id,
                "workspace_id": workspace_id,
                "agent_type": agent_type,
                "data_structure": data_structure,
                "recommended_chart": recommended_chart,
                "success_metric": success_metric,
                "metadata": metadata or {},
                "stored_at": datetime.utcnow().isoformat()
            }

            # Store to file
            file_path = self.visualization_patterns_path / f"{pattern_id}.json"
            with open(file_path, 'w') as f:
                json.dump(pattern_data, f, indent=2)

            logger.info(f"Stored visualization pattern: {pattern_id}")
            return pattern_id

        except Exception as e:
            logger.error(f"Failed to store visualization pattern: {e}")
            return ""

    async def retrieve_visualization_patterns(
        self,
        agent_type: str = None,
        workspace_id: str = None,
        data_structure_hint: Dict[str, Any] = None,
        limit: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Retrieve visualization patterns for similar data structures.

        Args:
            agent_type: Filter by agent type
            workspace_id: Filter by workspace
            data_structure_hint: Hint about the data structure to match
            limit: Maximum patterns to return

        Returns:
            List of visualization pattern dicts
        """
        if not self.enabled:
            return []

        try:
            pattern_files = list(self.visualization_patterns_path.glob("*.json"))

            patterns = []
            for file_path in pattern_files:
                with open(file_path, 'r') as f:
                    pattern = json.load(f)
                    
                    # Apply filters
                    if agent_type and pattern.get('agent_type') != agent_type:
                        continue
                    if workspace_id and pattern.get('workspace_id') != workspace_id:
                        continue
                        
                    patterns.append(pattern)

            # Sort by success metric (highest first)
            patterns.sort(key=lambda p: p.get('success_metric', 0), reverse=True)

            return patterns[:limit]

        except Exception as e:
            logger.error(f"Failed to retrieve visualization patterns: {e}")
            return []

    # ============================================================
    # CROSS-AGENT LEARNING PATTERNS
    # ============================================================

    async def store_cross_agent_pattern(
        self,
        source_agent_type: str,
        target_agent_type: str,
        similarity_context: Dict[str, Any],
        successful_adaptation: bool,
        metadata: Dict[str, Any] = None
    ) -> str:
        """
        Store patterns of successful adaptations between agent types.

        Args:
            source_agent_type: Original agent type
            target_agent_type: Target agent type
            similarity_context: Context showing why adaptation was made
            successful_adaptation: Whether the adaptation worked
            metadata: Additional metadata

        Returns:
            Pattern ID
        """
        if not self.enabled:
            return ""

        try:
            pattern_id = hashlib.md5(f"{source_agent_type}_{target_agent_type}_{datetime.utcnow().isoformat()}".encode()).hexdigest()[:16]

            pattern_data = {
                "pattern_id": pattern_id,
                "source_agent_type": source_agent_type,
                "target_agent_type": target_agent_type,
                "similarity_context": similarity_context,
                "successful_adaptation": successful_adaptation,
                "metadata": metadata or {},
                "stored_at": datetime.utcnow().isoformat()
            }

            # Store to file
            file_path = self.cross_agent_patterns_path / f"{pattern_id}.json"
            with open(file_path, 'w') as f:
                json.dump(pattern_data, f, indent=2)

            logger.info(f"Stored cross-agent pattern: {pattern_id}")
            return pattern_id

        except Exception as e:
            logger.error(f"Failed to store cross-agent pattern: {e}")
            return ""

    async def retrieve_cross_agent_patterns(
        self,
        source_agent_type: str = None,
        target_agent_type: str = None,
        limit: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Retrieve cross-agent learning patterns.

        Args:
            source_agent_type: Filter by source agent type
            target_agent_type: Filter by target agent type
            limit: Maximum patterns to return

        Returns:
            List of cross-agent pattern dicts
        """
        if not self.enabled:
            return []

        try:
            pattern_files = list(self.cross_agent_patterns_path.glob("*.json"))

            patterns = []
            for file_path in pattern_files:
                with open(file_path, 'r') as f:
                    pattern = json.load(f)
                    
                    # Apply filters
                    if source_agent_type and pattern.get('source_agent_type') != source_agent_type:
                        continue
                    if target_agent_type and pattern.get('target_agent_type') != target_agent_type:
                        continue
                        
                    patterns.append(pattern)

            # Sort by success and recency
            patterns.sort(key=lambda p: (
                p.get('successful_adaptation', False), 
                p.get('stored_at', '')
            ), reverse=True)

            return patterns[:limit]

        except Exception as e:
            logger.error(f"Failed to retrieve cross-agent patterns: {e}")
            return []

    # ============================================================
    # SIMILARITY SEARCH FOR AGENT PATTERNS
    # ============================================================

    async def find_similar_agent_workflows(
        self,
        user_input: str,
        agent_type: str,
        workspace_id: str,
        threshold: float = 0.7,
        limit: int = 5
    ) -> List[Tuple[Dict[str, Any], float]]:
        """
        Find similar agent workflows based on user input similarity.

        Args:
            user_input: Current user request
            agent_type: Type of agent being created
            workspace_id: Current workspace
            threshold: Minimum similarity score
            limit: Maximum results to return

        Returns:
            List of (workflow_data, similarity_score) tuples
        """
        if not self.enabled:
            return []

        try:
            # This is a simplified similarity calculation
            # In a production system, you'd use embeddings
            import difflib
            
            workflow_files = list(self.agent_workflows_path.glob("*.json"))
            results = []
            
            for file_path in workflow_files:
                with open(file_path, 'r') as f:
                    workflow = json.load(f)
                    
                    # Apply filters
                    if workflow.get('agent_type') != agent_type:
                        continue
                    if workflow.get('workspace_id') != workspace_id:
                        continue
                    if not workflow.get('success'):
                        continue
                        
                    # Calculate similarity based on user input
                    similarity = difflib.SequenceMatcher(None, user_input.lower(), workflow.get('user_input', '').lower()).ratio()
                    
                    if similarity >= threshold:
                        results.append((workflow, similarity))

            # Sort by similarity (highest first)
            results.sort(key=lambda x: x[1], reverse=True)

            return results[:limit]

        except Exception as e:
            logger.error(f"Failed to find similar agent workflows: {e}")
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

    async def clear_workspace_data(self, workspace_id: str):
        """
        Clear all MCP data for a workspace (for testing or data removal).

        Args:
            workspace_id: workspace UUID
        """
        if not self.enabled:
            return

        try:
            # Clear schema graphs
            for file_path in self.schema_graphs_path.glob(f"{workspace_id}_*.json"):
                file_path.unlink()

            # Clear agent memories
            for file_path in self.agent_memory_path.glob(f"{workspace_id}_*.json"):
                file_path.unlink()

            # Clear query embeddings (need to read to check workspace_id)
            for file_path in self.query_embeddings_path.glob("*.json"):
                with open(file_path, 'r') as f:
                    data = json.load(f)
                    if data.get('workspace_id') == workspace_id:
                        file_path.unlink()

            logger.info(f"Cleared MCP data for workspace {workspace_id}")

        except Exception as e:
            logger.error(f"Failed to clear workspace data: {e}")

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
mcp_storage_service = MCPStorageService()
