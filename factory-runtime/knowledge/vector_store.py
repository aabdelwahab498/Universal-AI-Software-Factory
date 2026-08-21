import math
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional, Tuple

@dataclass
class VectorRecord:
    id: str
    vector: List[float]
    payload: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)

@dataclass
class VectorSearchResult:
    record: VectorRecord
    score: float

class BaseVectorStore(ABC):
    @abstractmethod
    async def insert(self, record: VectorRecord) -> bool:
        pass

    @abstractmethod
    async def batch_insert(self, records: List[VectorRecord]) -> bool:
        pass

    @abstractmethod
    async def update(self, record: VectorRecord) -> bool:
        pass

    @abstractmethod
    async def delete(self, record_id: str) -> bool:
        pass

    @abstractmethod
    async def search(
        self,
        query_vector: List[float],
        top_k: int = 5,
        metadata_filter: Optional[Dict[str, Any]] = None
    ) -> List[VectorSearchResult]:
        pass

class InMemoryVectorStore(BaseVectorStore):
    """
    Production In-Memory Vector Store implementation with cosine similarity & metadata filtering.
    """
    def __init__(self):
        self._records: Dict[str, VectorRecord] = {}

    async def insert(self, record: VectorRecord) -> bool:
        self._records[record.id] = record
        return True

    async def batch_insert(self, records: List[VectorRecord]) -> bool:
        for r in records:
            self._records[r.id] = r
        return True

    async def update(self, record: VectorRecord) -> bool:
        self._records[record.id] = record
        return True

    async def delete(self, record_id: str) -> bool:
        return self._records.pop(record_id, None) is not None

    def _cosine_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        if not vec1 or not vec2 or len(vec1) != len(vec2):
            return 0.0
        dot = sum(a * b for a, b in zip(vec1, vec2))
        norm1 = math.sqrt(sum(a * a for a in vec1))
        norm2 = math.sqrt(sum(b * b for b in vec2))
        if norm1 == 0.0 or norm2 == 0.0:
            return 0.0
        return dot / (norm1 * norm2)

    def _matches_filter(self, record: VectorRecord, metadata_filter: Dict[str, Any]) -> bool:
        for k, v in metadata_filter.items():
            val = record.metadata.get(k) or record.payload.get(k)
            if val != v:
                return False
        return True

    async def search(
        self,
        query_vector: List[float],
        top_k: int = 5,
        metadata_filter: Optional[Dict[str, Any]] = None
    ) -> List[VectorSearchResult]:
        results = []
        for rec in self._records.values():
            if metadata_filter and not self._matches_filter(rec, metadata_filter):
                continue
            sim = self._cosine_similarity(query_vector, rec.vector)
            results.append(VectorSearchResult(record=rec, score=sim))

        results.sort(key=lambda r: r.score, reverse=True)
        return results[:top_k]
