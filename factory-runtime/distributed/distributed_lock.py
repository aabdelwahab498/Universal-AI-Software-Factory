"""
Distributed Lock (v0.15.0)
Distributed lock manager preventing duplicate execution across cluster nodes with lease timeouts,
auto-renewal, and lock expiration.
"""

import time
import uuid
from typing import Dict, Any, Optional


class DistributedLock:
    """Represents an active distributed lock lease."""

    def __init__(self, key: str, owner_node_id: str, ttl_sec: float = 10.0):
        self.key: str = key
        self.owner_node_id: str = owner_node_id
        self.lock_token: str = str(uuid.uuid4())
        self.acquired_at: float = time.time()
        self.expiration: float = time.time() + ttl_sec

    def is_expired(self) -> bool:
        return time.time() >= self.expiration


class DistributedLockManager:
    """
    Cluster distributed lock manager ensuring mutual exclusion.
    """

    def __init__(self):
        self.locks: Dict[str, DistributedLock] = {}

    def acquire_lock(self, key: str, owner_node_id: str, ttl_sec: float = 10.0) -> Optional[str]:
        """Attempts to acquire mutual exclusion lock for a key."""
        now = time.time()
        if key in self.locks:
            existing = self.locks[key]
            if not existing.is_expired():
                if existing.owner_node_id == owner_node_id:
                    # Lock re-entrance / renewal
                    existing.expiration = now + ttl_sec
                    return existing.lock_token
                return None  # Lock held by another node

        # Acquire new lock
        new_lock = DistributedLock(key, owner_node_id, ttl_sec)
        self.locks[key] = new_lock
        return new_lock.lock_token

    def release_lock(self, key: str, lock_token: str) -> bool:
        """Releases lock if token matches active lease."""
        if key in self.locks:
            existing = self.locks[key]
            if existing.lock_token == lock_token:
                del self.locks[key]
                return True
        return False

    def renew_lock(self, key: str, lock_token: str, extend_sec: float = 10.0) -> bool:
        """Renews expiration time for an active lock."""
        if key in self.locks:
            existing = self.locks[key]
            if existing.lock_token == lock_token and not existing.is_expired():
                existing.expiration = time.time() + extend_sec
                return True
        return False
