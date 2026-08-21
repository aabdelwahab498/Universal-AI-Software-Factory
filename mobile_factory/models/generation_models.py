"""
Code Generation Payload Models (v1.0.0)
Defines inputs and output payloads for Flutter code generation.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional
from mobile_factory.models.api_profile import ApiContractProfile


@dataclass
class GenerationRequest:
    """Request payload initiating Flutter mobile app code generation."""

    project_name: str
    target_architecture: str = "CLEAN_ARCHITECTURE"
    state_management: str = "RIVERPOD"
    api_contract: Optional[ApiContractProfile] = None
    screens_spec: List[Dict[str, Any]] = field(default_factory=list)
    options: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Serializes generation request to dictionary."""
        return {
            "project_name": self.project_name,
            "target_architecture": self.target_architecture,
            "state_management": self.state_management,
            "has_api_contract": self.api_contract is not None,
            "screens_count": len(self.screens_spec)
        }


@dataclass
class GenerationResult:
    """Result payload emitted after Flutter mobile app code generation."""

    success: bool
    generated_files: Dict[str, str] = field(default_factory=dict)  # relative_path -> source_code
    total_lines_generated: int = 0
    diagnostics: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Serializes generation result to dictionary."""
        return {
            "success": self.success,
            "generated_files_count": len(self.generated_files),
            "total_lines_generated": self.total_lines_generated,
            "diagnostics_count": len(self.diagnostics)
        }
