"""
Dependency Mapper Engine (v1.0.0)
Analyzes Dart imports, package dependencies, and layer violations to construct a DependencyMigrationGraph.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.models.semantic_models import SemanticProjectModel
from mobile_factory.benchmarking.debt_scanner import TechnicalDebtReport
from mobile_factory.migration.models import DependencyMigrationGraph


class DependencyMapper:
    """Dependency mapper analyzing import graphs, circular dependencies, and illegal layer boundaries."""

    def map_dependencies(
        self,
        semantic_model: SemanticProjectModel,
        debt_report: Optional[TechnicalDebtReport] = None
    ) -> DependencyMigrationGraph:
        """
        Maps dependency relationships into a DependencyMigrationGraph.

        Returns:
            DependencyMigrationGraph detailing direct dependencies, circular cycles, boundary violations, and migration edges.
        """
        direct_deps: List[Dict[str, Any]] = []
        circular_deps: List[Dict[str, Any]] = []
        layer_violations: List[Dict[str, Any]] = []
        migration_edges: List[Dict[str, Any]] = []

        # 1. Map dependency relations from semantic_model
        for dep in semantic_model.dependency_relations:
            edge = {
                "source": dep.source_uri,
                "target": dep.target_uri,
                "dependency_type": dep.dependency_type
            }
            direct_deps.append(edge)

            # Check layer violations (Presentation -> Data)
            if "presentation" in dep.source_uri.lower() and "data" in dep.target_uri.lower():
                viol = {
                    "source": dep.source_uri,
                    "target": dep.target_uri,
                    "violation_type": "PRESENTATION_DEPENDS_ON_DATA"
                }
                layer_violations.append(viol)
                migration_edges.append({
                    "source": dep.source_uri,
                    "target": dep.target_uri,
                    "action": "INVERT_DEPENDENCY_VIA_INTERFACE"
                })

        # 2. Check debt report for circular dependencies or additional violations
        if debt_report:
            for item in debt_report.items:
                if item.category == "CIRCULAR_DEPENDENCY":
                    circular_deps.append({
                        "message": item.message,
                        "affected": item.affected_components
                    })
                elif item.category == "BOUNDARY_VIOLATION":
                    layer_violations.append({
                        "message": item.message,
                        "affected": item.affected_components
                    })

        return DependencyMigrationGraph(
            direct_dependencies=direct_deps,
            circular_dependencies=circular_deps,
            layer_violations=layer_violations,
            migration_edges=migration_edges
        )
