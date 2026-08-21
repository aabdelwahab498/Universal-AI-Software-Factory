import json
import time
import hashlib
from pathlib import Path
from typing import Dict, Any, Optional

class KnowledgeCache:
    """
    Dual-tier Memory and Disk Caching Engine with TTL, LRU eviction, and invalidation.
    """
    def __init__(self, cache_dir: Optional[Path] = None, max_memory_entries: int = 500, default_ttl: float = 3600.0):
        self.max_memory_entries = max_memory_entries
        self.default_ttl = default_ttl
        self.cache_dir = cache_dir or Path(__file__).resolve().parent.parent.parent / ".knowledge_cache"
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self._memory_cache: Dict[str, Dict[str, Any]] = {}
        self._access_order: List[str] = []

    def _generate_key(self, key: str) -> str:
        return hashlib.sha256(key.encode("utf-8")).hexdigest()

    def get(self, key: str) -> Optional[Any]:
        k = self._generate_key(key)

        # Memory cache
        if k in self._memory_cache:
            entry = self._memory_cache[k]
            if time.time() < entry["expires_at"]:
                # Touch LRU
                if k in self._access_order:
                    self._access_order.remove(k)
                self._access_order.append(k)
                return entry["data"]
            else:
                self._memory_cache.pop(k, None)

        # Disk cache
        disk_file = self.cache_dir / f"{k}.json"
        if disk_file.exists():
            try:
                entry = json.loads(disk_file.read_text(encoding="utf-8"))
                if time.time() < entry.get("expires_at", 0):
                    self.set(key, entry["data"], ttl=entry.get("expires_at", 0) - time.time())
                    return entry["data"]
                else:
                    disk_file.unlink(missing_ok=True)
            except Exception:
                pass

        return None

    def set(self, key: str, data: Any, ttl: Optional[float] = None) -> None:
        k = self._generate_key(key)
        ttl_val = ttl if ttl is not None else self.default_ttl
        expires_at = time.time() + ttl_val

        # Evict LRU if at capacity
        if len(self._memory_cache) >= self.max_memory_entries and k not in self._memory_cache:
            lru_key = self._access_order.pop(0)
            self._memory_cache.pop(lru_key, None)

        entry = {"key": key, "expires_at": expires_at, "data": data}
        self._memory_cache[k] = entry
        if k in self._access_order:
            self._access_order.remove(k)
        self._access_order.append(k)

        # Disk cache write
        try:
            disk_file = self.cache_dir / f"{k}.json"
            disk_file.write_text(json.dumps(entry), encoding="utf-8")
        except Exception:
            pass

    def invalidate(self, key: str) -> bool:
        k = self._generate_key(key)
        mem_pop = self._memory_cache.pop(k, None)
        if k in self._access_order:
            self._access_order.remove(k)
        disk_file = self.cache_dir / f"{k}.json"
        disk_del = False
        if disk_file.exists():
            disk_file.unlink(missing_ok=True)
            disk_del = True
        return mem_pop is not None or disk_del

    def clear(self) -> None:
        self._memory_cache.clear()
        self._access_order.clear()
        if self.cache_dir.exists():
            for f in self.cache_dir.glob("*.json"):
                f.unlink(missing_ok=True)
