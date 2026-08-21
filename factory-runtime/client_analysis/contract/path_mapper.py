"""
Path Mapper & Parameter Normalizer (v1.0.0)
Normalizes route paths (/users/${id} -> /users/{id}) and generates required path parameters.
"""

from __future__ import annotations
import re
from typing import Dict, List, Any, Tuple


class PathMapper:
    """
    Normalizes path templates and constructs OpenAPI path parameter object arrays.
    """

    _PARAM_PATTERN = re.compile(r"\{([a-zA-Z0-9_]+)\}")

    @classmethod
    def normalize_path(cls, path: str) -> str:
        """
        Normalizes a route path to canonical OpenAPI syntax.
        """
        if not path or path == "UNKNOWN":
            return "UNKNOWN"
        clean = path.strip()
        if not clean.startswith("/"):
            clean = f"/{clean}"
        if len(clean) > 1 and clean.endswith("/"):
            clean = clean[:-1]
        return clean

    @classmethod
    def extract_path_parameters(cls, normalized_path: str) -> List[Dict[str, Any]]:
        """
        Extracts OpenAPI parameter object dicts for all path parameters in the route.
        """
        params: List[Dict[str, Any]] = []
        if not normalized_path or normalized_path == "UNKNOWN":
            return params

        matches = cls._PARAM_PATTERN.findall(normalized_path)
        for param_name in sorted(set(matches)):
            params.append({
                "name": param_name,
                "in": "path",
                "required": True,
                "schema": {"type": "string"}
            })
        return params
