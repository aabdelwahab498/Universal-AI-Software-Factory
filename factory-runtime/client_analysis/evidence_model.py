"""
Client API Evidence Model (v1.0.0)
Defines technology-neutral, immutable/domain-safe records for evidence extracted
from client source AST nodes (React/TypeScript, Vite, Axios, TanStack Query, Flutter/Dart, Dio, etc.).
Acts as the strict anti-hallucination boundary upstream of ContractBuilder and OpenAPI 3.x.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
import re
from typing import Dict, Any, List, Optional


class EvidenceConfidence(str, Enum):
    """
    Controlled vocabulary representing evidence certainty.
    """
    EXACT = "EXACT"                      # Explicitly observed network verb, route, or typed payload
    HIGH_CONFIDENCE = "HIGH_CONFIDENCE"  # Explicit call with minor structural normalization
    PARTIAL = "PARTIAL"                  # Observed partial route or untyped payload
    INFERRED = "INFERRED"                # Semantic naming interpretation (flagged for review)
    UNKNOWN = "UNKNOWN"                  # Dynamically constructed route or unresolvable expression
    CONFLICTING = "CONFLICTING"          # Independent client sources disagree


_SECRET_PATTERNS = [
    re.compile(r"bearer\s+[a-zA-Z0-9\-\._~\+\/]+=*", re.IGNORECASE),
    re.compile(r"sk-[a-zA-Z0-9]{20,}", re.IGNORECASE),
    re.compile(r"(api_?key|password|secret|token|credential)\s*=\s*['\"][^'\"]+['\"]", re.IGNORECASE),
]


def redact_secret_string(value: str) -> str:
    """
    Redacts credential strings or secret patterns, returning safe metadata representation.
    """
    if not value or not isinstance(value, str):
        return value
    sanitized = value
    for pattern in _SECRET_PATTERNS:
        if pattern.search(sanitized):
            sanitized = pattern.sub("[REDACTED_SECRET]", sanitized)
    return sanitized


@dataclass(frozen=True)
class SourceProvenance:
    """
    Auditable source location and provenance metadata for an evidence record.
    """
    source_technology: str               # e.g., "typescript", "dart", "csharp", "cpp"
    source_file: str                     # e.g., "src/api/users.ts"
    source_line: Optional[int] = None    # e.g., 42
    source_column: Optional[int] = None  # e.g., 12
    symbol_name: Optional[str] = None    # e.g., "fetchUsers", "UserService.get"
    evidence_kind: str = ""              # e.g., "call_expression", "retrofit_annotation"
    framework: str = ""                  # e.g., "react", "flutter", "axios", "dio"

    def to_dict(self) -> Dict[str, Any]:
        return {
            "source_technology": self.source_technology,
            "source_file": self.source_file,
            "source_line": self.source_line,
            "source_column": self.source_column,
            "symbol_name": self.symbol_name,
            "evidence_kind": self.evidence_kind,
            "framework": self.framework,
        }


@dataclass(frozen=True)
class PropertyEvidenceRecord:
    """
    Evidence record for a single request/response payload property.
    """
    property_name: str
    source_type: str                     # Original client type (e.g. "string", "int", "UserDto")
    observed_type: str                   # Mapped JSON/OpenAPI scalar type (e.g. "string", "integer")
    is_required: bool = False
    is_nullable: bool = False
    provenance: Optional[SourceProvenance] = None
    confidence: EvidenceConfidence = EvidenceConfidence.UNKNOWN

    def __post_init__(self) -> None:
        object.__setattr__(self, "property_name", redact_secret_string(self.property_name))

    def to_dict(self) -> Dict[str, Any]:
        return {
            "property_name": self.property_name,
            "source_type": self.source_type,
            "observed_type": self.observed_type,
            "is_required": self.is_required,
            "is_nullable": self.is_nullable,
            "provenance": self.provenance.to_dict() if self.provenance else None,
            "confidence": self.confidence.value,
        }


@dataclass(frozen=True)
class EndpointEvidenceRecord:
    """
    Evidence record for an HTTP endpoint interaction observed in client source code.
    """
    endpoint_id: str
    http_method: str                     # "GET", "POST", "PUT", "PATCH", "DELETE", "UNKNOWN"
    path: str                            # e.g., "/api/v1/users/{id}" or "UNKNOWN"
    is_path_explicit: bool = True
    http_client: str = ""                # e.g., "axios", "fetch", "dio", "retrofit"
    request_properties: List[PropertyEvidenceRecord] = field(default_factory=list)
    response_properties: List[PropertyEvidenceRecord] = field(default_factory=list)
    query_parameters: List[PropertyEvidenceRecord] = field(default_factory=list)
    headers: List[PropertyEvidenceRecord] = field(default_factory=list)
    content_type: str = "application/json"
    auth_detected: bool = False
    auth_scheme: str = ""                # "Bearer", "APIKey", "Cookie" (NO TOKEN VALUES)
    error_codes: List[int] = field(default_factory=list)
    provenance: Optional[SourceProvenance] = None
    confidence: EvidenceConfidence = EvidenceConfidence.UNKNOWN
    conflicting_sources: List[SourceProvenance] = field(default_factory=list)

    def __post_init__(self) -> None:
        object.__setattr__(self, "path", redact_secret_string(self.path))
        object.__setattr__(self, "auth_scheme", redact_secret_string(self.auth_scheme))

    def to_dict(self) -> Dict[str, Any]:
        return {
            "endpoint_id": self.endpoint_id,
            "http_method": self.http_method,
            "path": self.path,
            "is_path_explicit": self.is_path_explicit,
            "http_client": self.http_client,
            "request_properties": [p.to_dict() for p in self.request_properties],
            "response_properties": [p.to_dict() for p in self.response_properties],
            "query_parameters": [p.to_dict() for p in self.query_parameters],
            "headers": [p.to_dict() for p in self.headers],
            "content_type": self.content_type,
            "auth_detected": self.auth_detected,
            "auth_scheme": self.auth_scheme,
            "error_codes": sorted(self.error_codes),
            "provenance": self.provenance.to_dict() if self.provenance else None,
            "confidence": self.confidence.value,
            "conflicting_sources": [s.to_dict() for s in self.conflicting_sources],
        }


@dataclass(frozen=True)
class APIEvidenceRecord:
    """
    Top-level evidence aggregate containing endpoints and properties extracted from a client codebase.
    """
    record_id: str
    client_technology: str               # e.g., "react_typescript", "flutter_dart"
    provenance: Optional[SourceProvenance] = None
    endpoints: List[EndpointEvidenceRecord] = field(default_factory=list)
    properties: List[PropertyEvidenceRecord] = field(default_factory=list)
    confidence: EvidenceConfidence = EvidenceConfidence.UNKNOWN
    warnings: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "record_id": self.record_id,
            "client_technology": self.client_technology,
            "provenance": self.provenance.to_dict() if self.provenance else None,
            "endpoints": [e.to_dict() for e in self.endpoints],
            "properties": [p.to_dict() for p in self.properties],
            "confidence": self.confidence.value,
            "warnings": list(self.warnings),
        }
