"""
Query Embeddings Service
Generates and manages embeddings for natural language queries.
Enables semantic similarity search for better SQL generation.

Features:
- Generate embeddings using OpenAI API
- Store query-SQL pairs with embeddings
- Semantic similarity search
- Cache embeddings for performance
- Support for multiple embedding models
"""

import logging
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime
import hashlib
from openai import AsyncOpenAI

from backend.config import settings
from backend.services.studio.mcp_storage import mcp_storage_service

logger = logging.getLogger(__name__)


class QueryEmbeddingsService:
    """
    Service for generating and managing query embeddings.
    Uses OpenAI's embedding models for semantic understanding.
    """

    def __init__(self):
        self.client = AsyncOpenAI(api_key=settings.openai_api_key)
        self.model = getattr(settings, 'MCP_EMBEDDING_MODEL', 'text-embedding-3-small')
        self.dimension = getattr(settings, 'MCP_VECTOR_DIM', 1536)
        self.enabled = getattr(settings, 'MCP_ENABLED', False)

        # In-memory cache for recent embeddings
        self._embedding_cache: Dict[str, List[float]] = {}
        self._cache_max_size = 1000

    async def generate_embedding(self, text: str) -> List[float]:
        """
        Generate embedding vector for text.

        Args:
            text: Input text to embed

        Returns:
            Embedding vector (list of floats)
        """
        if not self.enabled:
            logger.warning("MCP/Embeddings disabled, returning empty vector")
            return []

        try:
            # Check cache first
            cache_key = hashlib.md5(text.encode()).hexdigest()
            if cache_key in self._embedding_cache:
                logger.debug(f"Embedding cache hit for: {text[:50]}...")
                return self._embedding_cache[cache_key]

            # Generate embedding using OpenAI
            response = await self.client.embeddings.create(
                model=self.model,
                input=text,
                encoding_format="float"
            )

            embedding = response.data[0].embedding

            # Cache the result
            self._add_to_cache(cache_key, embedding)

            logger.info(f"Generated embedding for: {text[:50]}... (dim={len(embedding)})")
            return embedding

        except Exception as e:
            logger.error(f"Failed to generate embedding: {e}")
            return []

    async def store_query_with_embedding(
        self,
        workspace_id: str,
        intent: str,
        sql_query: str,
        success: bool = True
    ) -> str:
        """
        Store query with its embedding for future similarity search.

        Args:
            workspace_id: workspace UUID
            intent: Natural language intent
            sql_query: Generated SQL query
            success: Whether query execution succeeded

        Returns:
            Query ID
        """
        if not self.enabled:
            return ""

        try:
            # Generate embedding
            embedding = await self.generate_embedding(intent)

            if not embedding:
                logger.warning("Empty embedding, skipping storage")
                return ""

            # Store in MCP
            query_id = await mcp_storage_service.store_query_embedding(
                workspace_id=workspace_id,
                intent=intent,
                sql_query=sql_query,
                embedding=embedding,
                success=success
            )

            logger.info(f"Stored query embedding: {query_id}")
            return query_id

        except Exception as e:
            logger.error(f"Failed to store query with embedding: {e}")
            return ""

    async def find_similar_queries(
        self,
        workspace_id: str,
        intent: str,
        threshold: float = 0.85,
        limit: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Find similar past queries using semantic similarity.

        Args:
            workspace_id: workspace UUID
            intent: Current intent to match
            threshold: Minimum similarity score (0.0-1.0)
            limit: Maximum results to return

        Returns:
            List of similar queries with metadata
        """
        if not self.enabled:
            return []

        try:
            # Generate embedding for current intent
            query_embedding = await self.generate_embedding(intent)

            if not query_embedding:
                return []

            # Search in MCP storage
            similar_results = await mcp_storage_service.search_similar_queries(
                workspace_id=workspace_id,
                query_embedding=query_embedding,
                threshold=threshold,
                limit=limit
            )

            # Format results
            formatted_results = []
            for query_data, similarity_score in similar_results:
                formatted_results.append({
                    "intent": query_data.get('intent'),
                    "sql_query": query_data.get('sql_query'),
                    "similarity_score": round(similarity_score, 4),
                    "stored_at": query_data.get('stored_at')
                })

            logger.info(
                f"Found {len(formatted_results)} similar queries "
                f"(threshold={threshold}, limit={limit})"
            )

            return formatted_results

        except Exception as e:
            logger.error(f"Failed to find similar queries: {e}")
            return []

    async def get_example_queries_for_intent(
        self,
        workspace_id: str,
        intent: str,
        min_similarity: float = 0.75,
        max_examples: int = 3
    ) -> List[str]:
        """
        Get example SQL queries for a given intent.
        Used to provide few-shot examples to LLM for better SQL generation.

        Args:
            workspace_id: workspace UUID
            intent: Natural language intent
            min_similarity: Minimum similarity threshold
            max_examples: Maximum examples to return

        Returns:
            List of SQL query strings
        """
        try:
            similar_queries = await self.find_similar_queries(
                workspace_id=workspace_id,
                intent=intent,
                threshold=min_similarity,
                limit=max_examples
            )

            # Extract just the SQL queries
            example_queries = [q['sql_query'] for q in similar_queries]

            if example_queries:
                logger.info(f"Providing {len(example_queries)} example queries for intent")

            return example_queries

        except Exception as e:
            logger.error(f"Failed to get example queries: {e}")
            return []

    async def batch_generate_embeddings(
        self,
        texts: List[str]
    ) -> List[List[float]]:
        """
        Generate embeddings for multiple texts in batch.
        More efficient than individual calls.

        Args:
            texts: List of texts to embed

        Returns:
            List of embedding vectors
        """
        if not self.enabled or not texts:
            return []

        try:
            # OpenAI supports batch embeddings
            response = await self.client.embeddings.create(
                model=self.model,
                input=texts,
                encoding_format="float"
            )

            embeddings = [item.embedding for item in response.data]

            # Cache all embeddings
            for text, embedding in zip(texts, embeddings):
                cache_key = hashlib.md5(text.encode()).hexdigest()
                self._add_to_cache(cache_key, embedding)

            logger.info(f"Generated {len(embeddings)} embeddings in batch")
            return embeddings

        except Exception as e:
            logger.error(f"Failed to generate batch embeddings: {e}")
            return []

    async def get_embedding_stats(self) -> Dict[str, Any]:
        """
        Get statistics about embeddings.

        Returns:
            Statistics dict
        """
        try:
            mcp_stats = mcp_storage_service.get_stats()

            return {
                "enabled": self.enabled,
                "model": self.model,
                "dimension": self.dimension,
                "cache_size": len(self._embedding_cache),
                "cache_max_size": self._cache_max_size,
                "total_stored": mcp_stats.get('query_embeddings_count', 0)
            }

        except Exception as e:
            logger.error(f"Failed to get embedding stats: {e}")
            return {"error": str(e)}

    def _add_to_cache(self, key: str, embedding: List[float]):
        """Add embedding to cache with LRU eviction."""
        if len(self._embedding_cache) >= self._cache_max_size:
            # Simple FIFO eviction (could be improved to true LRU)
            first_key = next(iter(self._embedding_cache))
            del self._embedding_cache[first_key]

        self._embedding_cache[key] = embedding

    def clear_cache(self):
        """Clear the embedding cache."""
        self._embedding_cache.clear()
        logger.info("Embedding cache cleared")

    async def reindex_workspace_queries(
        self,
        workspace_id: str,
        queries: List[Tuple[str, str]]
    ) -> int:
        """
        Reindex queries for a workspace (useful after schema changes).

        Args:
            workspace_id: workspace UUID
            queries: List of (intent, sql_query) tuples

        Returns:
            Number of queries reindexed
        """
        if not self.enabled:
            return 0

        try:
            # Generate embeddings in batch
            intents = [q[0] for q in queries]
            embeddings = await self.batch_generate_embeddings(intents)

            # Store each query with its embedding
            stored_count = 0
            for (intent, sql_query), embedding in zip(queries, embeddings):
                if embedding:
                    await mcp_storage_service.store_query_embedding(
                        workspace_id=workspace_id,
                        intent=intent,
                        sql_query=sql_query,
                        embedding=embedding,
                        success=True
                    )
                    stored_count += 1

            logger.info(f"Reindexed {stored_count} queries for workspace {workspace_id}")
            return stored_count

        except Exception as e:
            logger.error(f"Failed to reindex queries: {e}")
            return 0


# Global instance
query_embeddings_service = QueryEmbeddingsService()
