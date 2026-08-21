"""
DependencyAnalyzer & ImportGraphAnalyzer Component (v1.0.0)
Analyzes file import dependencies and cross-module reference graphs.
"""

from __future__ import annotations
from typing import List, Dict
from mobile_factory.models.semantic_models import DependencyRelation


class ImportGraphAnalyzer:
    """Analyzer constructing file-level import dependency graphs."""

    def analyze_imports(self, file_units: Dict[str, Dict[str, str]]) -> List[DependencyRelation]:
        """Maps file URI import directives into DependencyRelation objects."""
        relations: List[DependencyRelation] = []

        for file_path, unit_dict in file_units.items():
            directives = unit_dict.get("directives", [])
            for dir_dict in directives:
                if dir_dict.get("node_type") == "ImportDirective":
                    target_uri = dir_dict.get("uri", "")
                    is_pkg = target_uri.startswith("package:")
                    relations.append(DependencyRelation(
                        source_uri=file_path,
                        target_uri=target_uri,
                        is_package_dependency=is_pkg
                    ))

        return relations


class DependencyAnalyzer:
    """Analyzer evaluating overall package dependency topologies."""

    def __init__(self, import_analyzer: ImportGraphAnalyzer = None) -> None:
        self.import_analyzer = import_analyzer or ImportGraphAnalyzer()

    def analyze(self, file_units: Dict[str, Dict[str, str]]) -> List[DependencyRelation]:
        """Analyzes all import dependencies across file compilation units."""
        return self.import_analyzer.analyze_imports(file_units)
