"""
Client Analysis Package (v1.0.0)
Contains technology-neutral client source analysis abstractions, evidence models, and analyzer engine.
"""

from __future__ import annotations
from .evidence_model import (
    EvidenceConfidence,
    SourceProvenance,
    PropertyEvidenceRecord,
    EndpointEvidenceRecord,
    APIEvidenceRecord,
    redact_secret_string,
)
from .security import sanitize_evidence_dict
from .language_detector import LanguageDetector
from .static_resolver import StaticResolver
from .evidence_extractor import EvidenceExtractor
from .analyzer import ClientSourceAnalyzer

__all__ = [
    "EvidenceConfidence",
    "SourceProvenance",
    "PropertyEvidenceRecord",
    "EndpointEvidenceRecord",
    "APIEvidenceRecord",
    "redact_secret_string",
    "sanitize_evidence_dict",
    "LanguageDetector",
    "StaticResolver",
    "EvidenceExtractor",
    "ClientSourceAnalyzer",
]
