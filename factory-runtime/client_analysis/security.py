"""
Client Analysis Security & Secret Redaction Module (v1.0.0)
Ensures zero secrets, tokens, API keys, passwords, or credentials enter evidence records or logs.
"""

from __future__ import annotations
import re
from typing import Dict, Any

_SECRET_PATTERNS = [
    re.compile(r"bearer\s+[a-zA-Z0-9\-\._~\+\/]+=*", re.IGNORECASE),
    re.compile(r"sk-[a-zA-Z0-9]{20,}", re.IGNORECASE),
    re.compile(r"(api_?key|password|secret|token|credential)\s*=\s*['\"][^'\"]+['\"]", re.IGNORECASE),
    re.compile(r"Authorization:\s*Bearer\s+[^\s'\"]+", re.IGNORECASE),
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


def sanitize_evidence_dict(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Recursively sanitizes string values in dictionary structures.
    """
    sanitized: Dict[str, Any] = {}
    for k, v in data.items():
        if isinstance(v, str):
            sanitized[k] = redact_secret_string(v)
        elif isinstance(v, dict):
            sanitized[k] = sanitize_evidence_dict(v)
        elif isinstance(v, list):
            sanitized[k] = [
                sanitize_evidence_dict(item) if isinstance(item, dict)
                else (redact_secret_string(item) if isinstance(item, str) else item)
                for item in v
            ]
        else:
            sanitized[k] = v
    return sanitized
