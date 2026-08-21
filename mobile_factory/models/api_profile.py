"""
API Contract Profile Models (v1.0.0)
Defines ingested backend contract specifications for client HTTP network generation.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional


@dataclass
class EndpointSpec:
    """Represents a single backend API endpoint contract."""

    path: str
    http_method: str  # GET, POST, PUT, DELETE, PATCH
    operation_id: str
    summary: str = ""
    request_dto_name: Optional[str] = None
    response_dto_name: Optional[str] = None
    requires_auth: bool = True

    def to_dict(self) -> Dict[str, Any]:
        """Serializes endpoint spec to dictionary."""
        return {
            "path": self.path,
            "http_method": self.http_method,
            "operation_id": self.operation_id,
            "summary": self.summary,
            "request_dto_name": self.request_dto_name,
            "response_dto_name": self.response_dto_name,
            "requires_auth": self.requires_auth
        }


@dataclass
class ApiContractProfile:
    """Represents full OpenAPI or backend integration spec consumed by Mobile Factory."""

    base_url: str
    version: str = "1.0.0"
    auth_scheme: str = "BEARER_JWT"  # BEARER_JWT, OAUTH2, API_KEY, NONE
    endpoints: List[EndpointSpec] = field(default_factory=list)
    dtos: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Serializes API contract profile to dictionary."""
        return {
            "base_url": self.base_url,
            "version": self.version,
            "auth_scheme": self.auth_scheme,
            "endpoints_count": len(self.endpoints),
            "dtos_count": len(self.dtos)
        }
