"""
Security Mapper & Credential Sanitizer (v1.0.0)
Maps observed authentication evidence to OpenAPI securitySchemes while guaranteeing 0 secrets emitted.
"""

from __future__ import annotations
from typing import Dict, List, Any, Tuple

from ..security import redact_secret_string


class SecurityMapper:
    """
    Constructs OpenAPI security scheme definitions and guarantees secret sanitization.
    """

    @classmethod
    def build_security_schemes(cls, has_bearer_auth: bool = False) -> Tuple[Dict[str, Any], List[Dict[str, List[str]]]]:
        """
        Builds components.securitySchemes and global security requirement list.
        """
        schemes: Dict[str, Any] = {}
        requirements: List[Dict[str, List[str]]] = []

        if has_bearer_auth:
            schemes["bearerAuth"] = {
                "type": "http",
                "scheme": "bearer",
                "bearerFormat": "JWT"
            }
            requirements.append({"bearerAuth": []})

        return (schemes, requirements)

    @classmethod
    def sanitize_contract_data(cls, data: Any) -> Any:
        """
        Ensures no raw tokens, credentials, or secret literals exist in output contracts.
        """
        if isinstance(data, str):
            return redact_secret_string(data)
        if isinstance(data, dict):
            return {k: cls.sanitize_contract_data(v) for k, v in data.items()}
        if isinstance(data, list):
            return [cls.sanitize_contract_data(item) for item in data]
        return data
