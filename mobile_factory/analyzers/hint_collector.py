"""
ArchitectureHintCollector Component (v1.0.0)
Scans file and folder names to collect structural architectural hints (Clean Architecture, Feature-Based, MVVM).
"""

from __future__ import annotations
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Any, List


@dataclass
class ArchitectureHints:
    """Collected structural folder hints and layout pattern indicators."""

    has_domain_layer: bool = False
    has_data_layer: bool = False
    has_presentation_layer: bool = False
    has_features_folder: bool = False
    has_models_folder: bool = False
    has_blocs_folder: bool = False
    has_controllers_folder: bool = False
    discovered_layers: List[str] = field(default_factory=list)
    suggested_architecture: str = "UNKNOWN"

    def to_dict(self) -> Dict[str, Any]:
        """Serializes architecture hints to dictionary."""
        return {
            "has_domain_layer": self.has_domain_layer,
            "has_data_layer": self.has_data_layer,
            "has_presentation_layer": self.has_presentation_layer,
            "has_features_folder": self.has_features_folder,
            "has_models_folder": self.has_models_folder,
            "has_blocs_folder": self.has_blocs_folder,
            "has_controllers_folder": self.has_controllers_folder,
            "discovered_layers": self.discovered_layers,
            "suggested_architecture": self.suggested_architecture
        }


class ArchitectureHintCollector:
    """Collector component discovering architectural layout hints from file tree paths."""

    def collect_hints(self, lib_path: Path) -> ArchitectureHints:
        """Scans lib_path directory structure for layer hints."""
        hints = ArchitectureHints()
        if not lib_path.exists():
            return hints

        dir_names = {p.name.lower() for p in lib_path.rglob("*") if p.is_dir()}

        if "domain" in dir_names:
            hints.has_domain_layer = True
            hints.discovered_layers.append("domain")
        if "data" in dir_names:
            hints.has_data_layer = True
            hints.discovered_layers.append("data")
        if "presentation" in dir_names or "ui" in dir_names:
            hints.has_presentation_layer = True
            hints.discovered_layers.append("presentation")
        if "features" in dir_names:
            hints.has_features_folder = True
            hints.discovered_layers.append("features")
        if "models" in dir_names or "entities" in dir_names:
            hints.has_models_folder = True
            hints.discovered_layers.append("models")
        if "bloc" in dir_names or "blocs" in dir_names:
            hints.has_blocs_folder = True
            hints.discovered_layers.append("blocs")
        if "controllers" in dir_names or "viewmodels" in dir_names:
            hints.has_controllers_folder = True
            hints.discovered_layers.append("controllers")

        # Classify suggested architecture hint
        if hints.has_domain_layer and hints.has_data_layer and hints.has_presentation_layer:
            hints.suggested_architecture = "CLEAN_ARCHITECTURE"
        elif hints.has_features_folder:
            hints.suggested_architecture = "FEATURE_BASED"
        elif hints.has_controllers_folder or hints.has_blocs_folder:
            hints.suggested_architecture = "MVVM"

        return hints
