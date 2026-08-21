"""
Embedding Engine (v1.0.0)
Generates vector embeddings for projects, architecture, code, patterns, bugs, and documents.
Supports pluggable embedding provider interfaces.
"""

from __future__ import annotations
import math
import hashlib
from typing import List, Dict, Any


class BaseEmbeddingProvider:
    """Interface for pluggable embedding providers."""
    def embed_text(self, text: str, vector_dim: int = 64) -> List[float]:
        raise NotImplementedError


class DeterministicEmbeddingProvider(BaseEmbeddingProvider):
    """
    Lightweight, fast, deterministic vector embedding provider for offline/standalone factory execution.
    Generates normalized L2 unit vectors from text SHA-256 digests.
    """
    def embed_text(self, text: str, vector_dim: int = 64) -> List[float]:
        vector = []
        for i in range(vector_dim):
            seed_str = f"{text}_{i}"
            digest = hashlib.sha256(seed_str.encode('utf-8')).hexdigest()
            val = (int(digest[:8], 16) / 0xFFFFFFFF) * 2.0 - 1.0
            vector.append(val)
            
        # L2 Normalization
        norm = math.sqrt(sum(x * x for x in vector)) or 1.0
        return [round(x / norm, 6) for x in vector]


class EmbeddingEngine:
    """
    Primary interface for generating vector embeddings across factory entities.
    """

    def __init__(self, provider: Optional[BaseEmbeddingProvider] = None) -> None:
        self.provider = provider or DeterministicEmbeddingProvider()

    def generate_embedding(self, content: str) -> List[float]:
        """Generates a normalized embedding vector for the provided text."""
        return self.provider.embed_text(content)

    def calculate_cosine_similarity(self, vec_a: List[float], vec_b: List[float]) -> float:
        """Calculates cosine similarity between two equal-length vectors."""
        if not vec_a or not vec_b or len(vec_a) != len(vec_b):
            return 0.0
        dot_product = sum(a * b for a, b in zip(vec_a, vec_b))
        norm_a = math.sqrt(sum(a * a for a in vec_a))
        norm_b = math.sqrt(sum(b * b for b in vec_b))
        if norm_a == 0.0 or norm_b == 0.0:
            return 0.0
        return round(dot_product / (norm_a * norm_b), 4)
