import hashlib
import math
from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional, Union

class BaseEmbeddingAdapter(ABC):
    @abstractmethod
    async def generate_embedding(self, text: str, **kwargs) -> List[float]:
        pass

    @abstractmethod
    async def batch_embeddings(self, texts: List[str], **kwargs) -> List[List[float]]:
        pass

class DefaultDeterministicEmbeddingAdapter(BaseEmbeddingAdapter):
    """Fallback 64-dimensional normalized float vector generator for offline unit tests and simulation."""
    def __init__(self, dimension: int = 64):
        self.dimension = dimension

    async def generate_embedding(self, text: str, **kwargs) -> List[float]:
        vec = []
        for i in range(self.dimension):
            seed = f"{text}:{i}".encode("utf-8")
            h = int(hashlib.md5(seed).hexdigest(), 16)
            vec.append((h % 1000) / 1000.0)
        norm = math.sqrt(sum(x * x for x in vec)) or 1.0
        return [x / norm for x in vec]

    async def batch_embeddings(self, texts: List[str], **kwargs) -> List[List[float]]:
        res = []
        for t in texts:
            res.append(await self.generate_embedding(t, **kwargs))
        return res

class EmbeddingManager:
    """
    Pluggable Embedding Manager interfacing abstract BaseEmbeddingAdapters without provider-specific dependencies.
    """
    def __init__(self, adapter: Optional[BaseEmbeddingAdapter] = None):
        self.adapter = adapter or DefaultDeterministicEmbeddingAdapter()

    def set_adapter(self, adapter: BaseEmbeddingAdapter) -> None:
        self.adapter = adapter

    async def generate_embedding(self, text: str, **kwargs) -> List[float]:
        return await self.adapter.generate_embedding(text, **kwargs)

    async def batch_embeddings(self, texts: List[str], **kwargs) -> List[List[float]]:
        return await self.adapter.batch_embeddings(texts, **kwargs)

    async def update_embedding(self, text: str, **kwargs) -> List[float]:
        return await self.generate_embedding(text, **kwargs)

    async def delete_embedding(self, text_id: str) -> bool:
        return True
