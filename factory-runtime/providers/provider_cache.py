import json
import hashlib
import time
from pathlib import Path
from typing import Dict, Any, Optional

class ProviderCache:
    def __init__(self, cache_dir: Optional[Path] = None, default_ttl: float = 3600.0):
        self.default_ttl = default_ttl
        self.cache_dir = cache_dir or Path(__file__).resolve().parent.parent.parent / ".factory_cache"
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self._memory_cache: Dict[str, Dict[str, Any]] = {}

    def _generate_key(self, provider_id: str, prompt_or_messages: Any, kwargs: Dict[str, Any]) -> str:
        raw_str = f"{provider_id}:{json.dumps(prompt_or_messages, sort_keys=True)}:{json.dumps(kwargs, sort_keys=True)}"
        return hashlib.sha256(raw_str.encode("utf-8")).hexdigest()

    def get(self, provider_id: str, prompt_or_messages: Any, kwargs: Optional[Dict[str, Any]] = None) -> Optional[Dict[str, Any]]:
        kwargs = kwargs or {}
        key = self._generate_key(provider_id, prompt_or_messages, kwargs)

        # 1. Check memory cache
        if key in self._memory_cache:
            entry = self._memory_cache[key]
            if time.time() < entry["expires_at"]:
                return entry["data"]
            else:
                self._memory_cache.pop(key, None)

        # 2. Check disk cache
        disk_file = self.cache_dir / f"{key}.json"
        if disk_file.exists():
            try:
                entry = json.loads(disk_file.read_text(encoding="utf-8"))
                if time.time() < entry.get("expires_at", 0):
                    self._memory_cache[key] = entry  # Promote to memory
                    return entry["data"]
                else:
                    disk_file.unlink(missing_ok=True)
            except Exception:
                pass

        return None

    def set(self, provider_id: str, prompt_or_messages: Any, response_data: Dict[str, Any], kwargs: Optional[Dict[str, Any]] = None, ttl: Optional[float] = None) -> str:
        kwargs = kwargs or {}
        key = self._generate_key(provider_id, prompt_or_messages, kwargs)
        ttl_val = ttl if ttl is not None else self.default_ttl
        expires_at = time.time() + ttl_val

        entry = {
            "key": key,
            "provider_id": provider_id,
            "expires_at": expires_at,
            "data": response_data
        }

        # Store memory
        self._memory_cache[key] = entry

        # Store disk
        try:
            disk_file = self.cache_dir / f"{key}.json"
            disk_file.write_text(json.dumps(entry), encoding="utf-8")
        except Exception:
            pass

        return key

    def invalidate(self, key: str) -> bool:
        mem_pop = self._memory_cache.pop(key, None)
        disk_file = self.cache_dir / f"{key}.json"
        disk_del = False
        if disk_file.exists():
            disk_file.unlink(missing_ok=True)
            disk_del = True
        return mem_pop is not None or disk_del

    def clear(self) -> None:
        self._memory_cache.clear()
        if self.cache_dir.exists():
            for f in self.cache_dir.glob("*.json"):
                f.unlink(missing_ok=True)
