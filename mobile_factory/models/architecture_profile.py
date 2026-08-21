"""
Architecture & State Management Profile Models (v1.0.0)
Defines structural pattern classifications and state management metadata models.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Dict, Any, List


@dataclass
class ArchitectureProfile:
    """Represents detected high-level structural pattern boundaries (Clean Architecture, Feature-Based, etc.)."""

    pattern_type: str  # CLEAN_ARCHITECTURE, FEATURE_BASED, MVVM, MVC, UNKNOWN
    confidence_score: float = 1.0  # 0.0 to 1.0
    layer_paths: Dict[str, str] = field(default_factory=dict)
    is_valid_clean_architecture: bool = True
    boundary_violations: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        """Serializes architecture profile to dictionary."""
        return {
            "pattern_type": self.pattern_type,
            "confidence_score": self.confidence_score,
            "layer_paths": self.layer_paths,
            "is_valid_clean_architecture": self.is_valid_clean_architecture,
            "boundary_violations_count": len(self.boundary_violations)
        }


@dataclass
class StateManagementProfile:
    """Represents detected state management libraries, reactive patterns, and provider models."""

    primary_framework: str  # RIVERPOD, BLOC, CUBIT, PROVIDER, GETX, UNKNOWN
    uses_codegen: bool = False
    state_classes: List[str] = field(default_factory=list)
    notifier_classes: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        """Serializes state management profile to dictionary."""
        return {
            "primary_framework": self.primary_framework,
            "uses_codegen": self.uses_codegen,
            "state_classes_count": len(self.state_classes),
            "notifier_classes_count": len(self.notifier_classes)
        }
