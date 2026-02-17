"""
Cache Manager
Central caching layer for the platform.
Supports both Redis and in-memory caching with automatic fallback.

Features:
- Query result caching
- Blueprint caching
- Schema caching
- Automatic TTL management
- Cache invalidation
- Statistics and monitoring
"""

import logging
import hashlib
import json
from typing import Any, Optional, Dict
from datetime import datetime, timedelta
import pickle

try:
    import redis.asyncio as redis
    REDIS_AVAILABLE = True
except ImportError:
    REDIS_AVAILABLE = False
    redis = None

from backend.config import settings

logger = logging.getLogger(__name__)


class CacheManagerService:
    """
    Central cache manager with Redis backend and in-memory fallback.
    """

    def __init__(self):
        self.redis_client: Optional[redis.Redis] = None
        self.memory_cache: Dict[str, tuple] = {}  # (value, expiry_time)
        self.cache_enabled = getattr(settings, 'CACHE_ENABLED', True)
        self.use_redis = REDIS_AVAILABLE and self.cache_enabled

        # Cache TTL settings (in seconds)
        self.default_ttl = 900  # 15 minutes
        self.ttl_by_type = {
            "query_result": 900,      # 15 minutes
            "blueprint": 3600,         # 1 hour
            "schema": 86400,           # 24 hours
            "semantic_cache": 1800     # 30 minutes
        }

        # Initialize Redis if available
        if self.use_redis:
            self._init_redis()
        else:
            logger.warning("Redis not available, using in-memory cache")

    def _init_redis(self):
        """Initialize Redis connection."""
        try:
            redis_url = getattr(settings, 'REDIS_URL', 'redis://localhost:6379/0')
            self.redis_client = redis.from_url(
                redis_url,
                encoding="utf-8",
                decode_responses=False  # We'll handle encoding ourselves
            )
            logger.info(f"Redis cache initialized: {redis_url}")
        except Exception as e:
            logger.error(f"Failed to initialize Redis: {e}")
            self.use_redis = False

    def _generate_key(self, prefix: str, *args) -> str:
        """
        Generate cache key from prefix and arguments.

        Args:
            prefix: Key prefix (e.g., 'query', 'blueprint')
            *args: Arguments to hash into key

        Returns:
            Cache key string
        """
        # Convert args to stable string representation
        key_parts = [str(arg) for arg in args]
        key_string = ":".join(key_parts)

        # Hash for consistent length
        key_hash = hashlib.md5(key_string.encode()).hexdigest()

        return f"{prefix}:{key_hash}"

    async def get(self, key: str) -> Optional[Any]:
        """
        Get value from cache.

        Args:
            key: Cache key

        Returns:
            Cached value or None if not found
        """
        if not self.cache_enabled:
            return None

        try:
            # Try Redis first
            if self.use_redis and self.redis_client:
                value = await self.redis_client.get(key)
                if value:
                    logger.debug(f"Cache hit (Redis): {key[:50]}...")
                    return pickle.loads(value)

            # Fallback to memory cache
            if key in self.memory_cache:
                value, expiry = self.memory_cache[key]
                if expiry is None or datetime.utcnow() < expiry:
                    logger.debug(f"Cache hit (memory): {key[:50]}...")
                    return value
                else:
                    # Expired, remove from cache
                    del self.memory_cache[key]

            return None

        except Exception as e:
            logger.error(f"Cache get error for key {key}: {e}")
            return None

    async def set(
        self,
        key: str,
        value: Any,
        ttl: Optional[int] = None,
        cache_type: str = "default"
    ) -> bool:
        """
        Set value in cache with TTL.

        Args:
            key: Cache key
            value: Value to cache
            ttl: Time-to-live in seconds (None = use default for type)
            cache_type: Type of cache (affects default TTL)

        Returns:
            True if successful
        """
        if not self.cache_enabled:
            return False

        try:
            # Determine TTL
            if ttl is None:
                ttl = self.ttl_by_type.get(cache_type, self.default_ttl)

            # Try Redis first
            if self.use_redis and self.redis_client:
                serialized = pickle.dumps(value)
                await self.redis_client.setex(key, ttl, serialized)
                logger.debug(f"Cache set (Redis): {key[:50]}... (TTL={ttl}s)")
                return True

            # Fallback to memory cache
            expiry = datetime.utcnow() + timedelta(seconds=ttl) if ttl else None
            self.memory_cache[key] = (value, expiry)
            logger.debug(f"Cache set (memory): {key[:50]}... (TTL={ttl}s)")

            # Limit memory cache size (simple LRU)
            if len(self.memory_cache) > 1000:
                # Remove oldest entries
                sorted_items = sorted(
                    self.memory_cache.items(),
                    key=lambda x: x[1][1] or datetime.max
                )
                for old_key, _ in sorted_items[:100]:
                    del self.memory_cache[old_key]

            return True

        except Exception as e:
            logger.error(f"Cache set error for key {key}: {e}")
            return False

    async def delete(self, key: str) -> bool:
        """
        Delete key from cache.

        Args:
            key: Cache key

        Returns:
            True if deleted
        """
        if not self.cache_enabled:
            return False

        try:
            # Delete from Redis
            if self.use_redis and self.redis_client:
                await self.redis_client.delete(key)

            # Delete from memory cache
            if key in self.memory_cache:
                del self.memory_cache[key]

            logger.debug(f"Cache delete: {key[:50]}...")
            return True

        except Exception as e:
            logger.error(f"Cache delete error for key {key}: {e}")
            return False

    async def delete_pattern(self, pattern: str) -> int:
        """
        Delete all keys matching pattern.

        Args:
            pattern: Key pattern (e.g., 'workspace:123:*')

        Returns:
            Number of keys deleted
        """
        if not self.cache_enabled:
            return 0

        deleted_count = 0

        try:
            # Delete from Redis
            if self.use_redis and self.redis_client:
                keys = []
                async for key in self.redis_client.scan_iter(match=pattern):
                    keys.append(key)

                if keys:
                    deleted_count = await self.redis_client.delete(*keys)

            # Delete from memory cache
            memory_keys = [k for k in self.memory_cache.keys() if self._matches_pattern(k, pattern)]
            for key in memory_keys:
                del self.memory_cache[key]
                deleted_count += 1

            if deleted_count > 0:
                logger.info(f"Cache invalidation: deleted {deleted_count} keys matching '{pattern}'")

            return deleted_count

        except Exception as e:
            logger.error(f"Cache delete pattern error for '{pattern}': {e}")
            return 0

    def _matches_pattern(self, key: str, pattern: str) -> bool:
        """Check if key matches pattern (simple * wildcard support)."""
        import re
        regex_pattern = pattern.replace('*', '.*')
        return bool(re.match(f"^{regex_pattern}$", key))

    async def invalidate_workspace_cache(self, workspace_id: str) -> int:
        """
        Invalidate all cache entries for a workspace.

        Args:
            workspace_id: workspace UUID

        Returns:
            Number of keys invalidated
        """
        pattern = f"*{workspace_id}*"
        return await self.delete_pattern(pattern)

    async def get_stats(self) -> Dict[str, Any]:
        """
        Get cache statistics.

        Returns:
            Statistics dict
        """
        stats = {
            "enabled": self.cache_enabled,
            "backend": "redis" if self.use_redis else "memory",
            "memory_cache_size": len(self.memory_cache)
        }

        # Get Redis stats if available
        if self.use_redis and self.redis_client:
            try:
                info = await self.redis_client.info()
                stats.update({
                    "redis_used_memory": info.get('used_memory_human'),
                    "redis_connected_clients": info.get('connected_clients'),
                    "redis_total_keys": info.get('db0', {}).get('keys', 0)
                })
            except Exception as e:
                logger.error(f"Failed to get Redis stats: {e}")

        return stats

    async def clear_all(self) -> bool:
        """
        Clear all cache (use with caution!).

        Returns:
            True if successful
        """
        try:
            # Clear Redis
            if self.use_redis and self.redis_client:
                await self.redis_client.flushdb()

            # Clear memory cache
            self.memory_cache.clear()

            logger.warning("All cache cleared")
            return True

        except Exception as e:
            logger.error(f"Failed to clear cache: {e}")
            return False

    async def close(self):
        """Close Redis connection."""
        if self.redis_client:
            await self.redis_client.close()


# Global cache manager instance
cache_manager_service = CacheManagerService()
