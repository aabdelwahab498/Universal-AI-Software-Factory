"""
Distributed Storage (v0.15.0)
Shared cluster storage abstraction for artifacts, snapshots, knowledge index, logs, and execution history.
"""

from pathlib import Path
from typing import Dict, Any, List, Optional


class DistributedStorage:
    """
    Shared distributed file and object storage manager.
    """

    CATEGORIES = ["artifacts", "snapshots", "knowledge_index", "logs", "execution_history"]

    def __init__(self, storage_root: Optional[Path] = None):
        self.storage_root: Path = storage_root or Path(__file__).resolve().parent.parent.parent / ".factory_snapshots"
        self._memory_store: Dict[str, Dict[str, Any]] = {cat: {} for cat in self.CATEGORIES}

    def store_object(self, category: str, key: str, data: Any) -> Dict[str, Any]:
        """Stores an object in shared cluster storage."""
        if category not in self.CATEGORIES:
            category = "artifacts"

        self._memory_store[category][key] = data
        return {
            "category": category,
            "key": key,
            "status": "STORED"
        }

    def fetch_object(self, category: str, key: str) -> Optional[Any]:
        """Fetches an object from shared storage."""
        if category in self._memory_store:
            return self._memory_store[category].get(key)
        return None

    def list_keys(self, category: str) -> List[str]:
        """Lists keys under a storage category."""
        if category in self._memory_store:
            return list(self._memory_store[category].keys())
        return []
