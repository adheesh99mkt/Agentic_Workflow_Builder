"""
Result Cache Service
Caches query execution results to avoid redundant database queries.

Features:
- Hash-based cache key generation
- workspace-isolated caching
- Automatic TTL based on query type
- Cache invalidation on schema changes
- Database-backed persistence for long-term cache
"""

import logging
import hashlib
import json
from typing import Any, Dict, Optional, List
from datetime import datetime, timedelta
from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete, and_

from backend.services.shared.cache_manager import cache_manager_service
from backend.models import QueryCache

logger = logging.getLogger(__name__)


class ResultCacheService:
    """
    Service for caching query execution results.
    Uses two-tier caching: Redis (fast) + Database (persistent).
    """

    @staticmethod
    def _generate_cache_key(
        workspace_id: str,
        sql_query: str,
        db_config_hash: str
    ) -> str:
        """
        Generate cache key for query result.

        Args:
            workspace_id: workspace UUID
            sql_query: SQL query string
            db_config_hash: Hash of database configuration

        Returns:
            Cache key
        """
        # Normalize SQL (remove extra whitespace)
        normalized_sql = " ".join(sql_query.split())

        # Create composite key
        key_string = f"{workspace_id}:{normalized_sql}:{db_config_hash}"
        key_hash = hashlib.sha256(key_string.encode()).hexdigest()

        return f"query:{workspace_id}:{key_hash[:16]}"

    @staticmethod
    def _hash_db_config(db_config: Dict[str, Any]) -> str:
        """Hash database configuration (excluding credentials)."""
        # Extract only relevant config parts
        config_parts = {
            "host": db_config.get("host"),
            "port": db_config.get("port"),
            "database": db_config.get("database")
        }
        config_str = json.dumps(config_parts, sort_keys=True)
        return hashlib.md5(config_str.encode()).hexdigest()[:8]

    @staticmethod
    def _determine_ttl(sql_query: str) -> int:
        """
        Determine appropriate TTL based on query characteristics.

        Args:
            sql_query: SQL query string

        Returns:
            TTL in seconds
        """
        sql_upper = sql_query.upper()

        # Aggregation queries (SUM, AVG, COUNT) - longer cache
        if any(agg in sql_upper for agg in ['SUM(', 'AVG(', 'COUNT(', 'GROUP BY']):
            return 900  # 15 minutes

        # Real-time data (recent timestamps) - shorter cache
        if 'CURRENT_DATE' in sql_upper or 'NOW()' in sql_upper:
            return 300  # 5 minutes

        # Default
        return 600  # 10 minutes

    @staticmethod
    def _serialize_result(result: Any) -> Dict[str, Any]:
        """
        Serialize query result for caching.
        Handles Decimal, datetime, and other non-JSON types.
        """
        def default_serializer(obj):
            if isinstance(obj, Decimal):
                return float(obj)
            elif isinstance(obj, datetime):
                return obj.isoformat()
            elif isinstance(obj, (list, tuple)):
                return list(obj)
            elif isinstance(obj, dict):
                return {k: default_serializer(v) for k, v in obj.items()}
            else:
                return str(obj)

        if isinstance(result, (list, tuple)):
            return {"data": [default_serializer(row) for row in result]}
        elif isinstance(result, dict):
            return {"data": default_serializer(result)}
        else:
            return {"data": default_serializer(result)}

    @staticmethod
    async def get_cached_result(
        workspace_id: str,
        sql_query: str,
        db_config: Dict[str, Any]
    ) -> Optional[Dict[str, Any]]:
        """
        Retrieve cached query result.

        Args:
            workspace_id: workspace UUID
            sql_query: SQL query
            db_config: Database configuration

        Returns:
            Cached result dict or None
        """
        try:
            db_config_hash = ResultCacheService._hash_db_config(db_config)
            cache_key = ResultCacheService._generate_cache_key(
                workspace_id, sql_query, db_config_hash
            )

            # Try Redis cache first (fast path)
            cached_result = await cache_manager_service.get(cache_key)

            if cached_result:
                logger.info(f"Query result cache hit (Redis): {cache_key[:30]}...")
                return cached_result

            logger.debug(f"Query result cache miss: {cache_key[:30]}...")
            return None

        except Exception as e:
            logger.error(f"Failed to get cached result: {e}")
            return None

    @staticmethod
    async def store_result(
        workspace_id: str,
        sql_query: str,
        db_config: Dict[str, Any],
        result: Any,
        db: Optional[AsyncSession] = None
    ) -> bool:
        """
        Store query result in cache.

        Args:
            workspace_id: workspace UUID
            sql_query: SQL query
            db_config: Database configuration
            result: Query result to cache
            db: Database session for persistent cache (optional)

        Returns:
            True if successful
        """
        try:
            db_config_hash = ResultCacheService._hash_db_config(db_config)
            cache_key = ResultCacheService._generate_cache_key(
                workspace_id, sql_query, db_config_hash
            )

            # Serialize result
            serialized_result = ResultCacheService._serialize_result(result)

            # Determine TTL
            ttl = ResultCacheService._determine_ttl(sql_query)

            # Store in Redis cache (fast path)
            await cache_manager_service.set(
                cache_key,
                serialized_result,
                ttl=ttl,
                cache_type="query_result"
            )

            # Optionally store in database for persistence
            if db:
                await ResultCacheService._store_in_db(
                    db, workspace_id, sql_query, db_config_hash,
                    serialized_result, ttl
                )

            logger.info(f"Cached query result: {cache_key[:30]}... (TTL={ttl}s)")
            return True

        except Exception as e:
            logger.error(f"Failed to store result in cache: {e}")
            return False

    @staticmethod
    async def _store_in_db(
        db: AsyncSession,
        workspace_id: str,
        sql_query: str,
        db_config_hash: str,
        result_snapshot: Dict[str, Any],
        ttl: int
    ):
        """Store result in database QueryCache table."""
        try:
            from models import QueryCache
            import uuid

            cache_key = ResultCacheService._generate_cache_key(
                workspace_id, sql_query, db_config_hash
            )

            # Check if entry exists
            result = await db.execute(
                select(QueryCache).where(
                    and_(
                        QueryCache.workspace_id == uuid.UUID(workspace_id),
                        QueryCache.hash == cache_key
                    )
                )
            )
            existing = result.scalar_one_or_none()

            if existing:
                # Update existing
                existing.result_snapshot = result_snapshot
                existing.expires_at = datetime.utcnow() + timedelta(seconds=ttl)
            else:
                # Create new
                query_cache = QueryCache(
                    workspace_id=uuid.UUID(workspace_id),
                    hash=cache_key,
                    query_text=sql_query[:1000],  # Limit length
                    result_snapshot=result_snapshot,
                    expires_at=datetime.utcnow() + timedelta(seconds=ttl)
                )
                db.add(query_cache)

            await db.commit()

        except Exception as e:
            logger.error(f"Failed to store in database cache: {e}")
            await db.rollback()

    @staticmethod
    async def invalidate_workspace_cache(workspace_id: str) -> int:
        """
        Invalidate all cached results for a workspace.
        Typically called after schema changes.

        Args:
            workspace_id: workspace UUID

        Returns:
            Number of cache entries invalidated
        """
        try:
            # Invalidate Redis cache
            pattern = f"query:{workspace_id}:*"
            count = await cache_manager_service.delete_pattern(pattern)

            logger.info(f"Invalidated {count} cached results for workspace {workspace_id}")
            return count

        except Exception as e:
            logger.error(f"Failed to invalidate workspace cache: {e}")
            return 0

    @staticmethod
    async def invalidate_expired_db_cache(db: AsyncSession) -> int:
        """
        Clean up expired entries from database cache.
        Should be run periodically.

        Args:
            db: Database session

        Returns:
            Number of entries removed
        """
        try:
            result = await db.execute(
                delete(QueryCache).where(
                    QueryCache.expires_at < datetime.utcnow()
                )
            )
            count = result.rowcount
            await db.commit()

            if count > 0:
                logger.info(f"Cleaned up {count} expired cache entries from database")

            return count

        except Exception as e:
            logger.error(f"Failed to clean expired cache: {e}")
            await db.rollback()
            return 0

    @staticmethod
    async def get_cache_stats(workspace_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Get cache statistics.

        Args:
            workspace_id: Optional workspace filter

        Returns:
            Statistics dict
        """
        try:
            cache_stats = await cache_manager_service.get_stats()

            stats = {
                "cache_backend": cache_stats.get("backend"),
                "cache_enabled": cache_stats.get("enabled"),
                "memory_cache_size": cache_stats.get("memory_cache_size", 0)
            }

            if workspace_id:
                stats["workspace_id"] = workspace_id

            return stats

        except Exception as e:
            logger.error(f"Failed to get cache stats: {e}")
            return {"error": str(e)}


# Global instance
result_cache_service = ResultCacheService()
