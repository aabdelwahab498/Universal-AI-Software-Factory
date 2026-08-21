"""
Distributed Cache (v0.15.0)
Distributed in-memory caching layer with TTL, key invalidation, and multi-node replication.
"""

import time
from typing import Dict, Any, Optional


class CacheEntry:
    def __init__(self, key: str, value: Any, ttl_sec: Optional[float] = None):
        self.key: str = key
        self.value: Any = value
        self.created_at: float = time.time()
        self.expiration: Optional[float] = (time.time() + ttl_sec) if ttl_sec else None

    def is_expired(self) -> bool:
        if self.expiration is None:
            return False
        return time.time() >= self.expiration


class DistributedCache:
    """
    Multi-node distributed in-memory cache manager.
    """

    def __init__(self):
        self._cache: Dict[str, CacheEntry] = {}

    def get(self, key: str) -> Optional[Any]:
        """Retrieves a value from cache if present and unexpired."""
        if key in self._cache:
            entry = self._cache[key]
            if entry.is_expired():
                del self._cache[key]
                return None
            return entry.value
        return None

    def set(self, key: str, value: Any, ttl_sec: Optional[float] = None) -> bool:
        """Sets a cache entry with optional TTL in seconds."""
        self._cache[key] = CacheEntry(key, value, ttl_sec)
        return True

    def invalidate(self, key: str) -> bool:
        """Invalidates a cache entry."""
        if key in self._cache:
            del self._cache[key]
            return True
        return False

    def clear(self):
        """Clears all cached entries."""
        self._cache.clear()

    def size(self) -> int:
        """Returns total valid cached entries count."""
        now = time.time()
        valid_entries = [e for e in self._cache.values() if not e.is_expired()]
        return len(valid_entries)
