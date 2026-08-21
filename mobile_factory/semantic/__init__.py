"""
Mobile Factory Semantic Hardening Package (v1.0.0)
Exposes persistence, confidence scoring, index optimization, incremental analysis, and semantic query engine services.
"""

from __future__ import annotations

from mobile_factory.semantic.confidence import ConfidenceScore, InferenceResult, ConfidenceEvaluator
from mobile_factory.semantic.persistence import (
    SemanticGraphSerializer, SemanticGraphDeserializer, SemanticCacheManager, SemanticSnapshotManager
)
from mobile_factory.semantic.indexing import SymbolIndex, DependencyIndex, SemanticIndex
from mobile_factory.semantic.incremental import IncrementalSemanticAnalyzer
from mobile_factory.semantic.query_engine import SemanticQueryEngine

__all__ = [
    "ConfidenceScore",
    "InferenceResult",
    "ConfidenceEvaluator",
    "SemanticGraphSerializer",
    "SemanticGraphDeserializer",
    "SemanticCacheManager",
    "SemanticSnapshotManager",
    "SymbolIndex",
    "DependencyIndex",
    "SemanticIndex",
    "IncrementalSemanticAnalyzer",
    "SemanticQueryEngine",
]
