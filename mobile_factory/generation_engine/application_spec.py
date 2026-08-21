"""
Application Specification Engine (v1.0.0)
Defines ApplicationSpecification requirements model and ApplicationSpecValidator.
"""

from __future__ import annotations
import uuid
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional


@dataclass
class ApplicationSpecification:
    """Represents full application requirements prior to cross-platform code generation."""
    application_name: str
    description: str = ""
    application_type: str = "FULL_STACK"  # MOBILE, WEB, BACKEND, AI_SERVICE, FULL_STACK
    target_platforms: List[str] = field(default_factory=lambda: ["FLUTTER", "DOTNET_BACKEND", "FASTAPI_AI"])
    architecture_style: str = "CLEAN_ARCHITECTURE"
    features: List[str] = field(default_factory=lambda: ["authentication", "dashboard", "settings"])
    entities: List[str] = field(default_factory=lambda: ["User", "Product", "Order"])
    authentication_required: bool = True
    database_type: str = "POSTGRESQL"
    api_requirements: List[str] = field(default_factory=lambda: ["REST_JSON", "OPENAPI"])
    ai_capabilities: List[str] = field(default_factory=lambda: ["RAG_CHAT", "AGENT_WORKFLOW"])
    spec_id: str = field(default_factory=lambda: str(uuid.uuid4()))

    def to_dict(self) -> Dict[str, Any]:
        """Serializes application specification to dictionary."""
        return {
            "spec_id": self.spec_id,
            "application_name": self.application_name,
            "description": self.description,
            "application_type": self.application_type,
            "target_platforms": self.target_platforms,
            "architecture_style": self.architecture_style,
            "features": self.features,
            "entities": self.entities,
            "authentication_required": self.authentication_required,
            "database_type": self.database_type,
            "api_requirements": self.api_requirements,
            "ai_capabilities": self.ai_capabilities
        }


class ApplicationSpecValidator:
    """Validator validating application specification completeness."""

    def validate_spec(self, spec: ApplicationSpecification) -> Dict[str, Any]:
        """
        Validates an ApplicationSpecification.

        Returns:
            Dict with valid (bool) and errors (List[str]).
        """
        errors: List[str] = []

        if not spec.application_name or not spec.application_name.strip():
            errors.append("Application name cannot be empty.")

        if not spec.target_platforms:
            errors.append("At least one target platform must be specified.")

        valid_platforms = {"FLUTTER", "REACT", "DOTNET_BACKEND", "FASTAPI_AI"}
        for p in spec.target_platforms:
            if p not in valid_platforms:
                errors.append(f"Unsupported target platform '{p}'. Supported platforms: {sorted(list(valid_platforms))}.")

        return {
            "valid": len(errors) == 0,
            "errors": errors
        }
