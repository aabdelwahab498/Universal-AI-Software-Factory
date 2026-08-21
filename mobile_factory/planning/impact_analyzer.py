"""
Change Impact Analyzer Engine (v1.0.0)
Analyzes semantic graphs and dependency trees to discover affected classes, layers, and dependency propagation.
"""

from __future__ import annotations
from typing import List, Dict, Set
from mobile_factory.planning.models import AffectedComponent
from mobile_factory.agents.semantic_connector import SemanticKnowledgeProvider


class ChangeImpactAnalyzer:
    """Analyzer evaluating dependency propagation and layer impact for proposed changes."""

    def analyze_impact(
        self,
        knowledge_provider: SemanticKnowledgeProvider,
        target_component_names: List[str]
    ) -> List[AffectedComponent]:
        """Scans dependency graph and determines all directly and indirectly affected components."""
        affected_map: Dict[str, AffectedComponent] = {}
        classes = knowledge_provider.get_classes()

        # 1. Direct targets
        for comp_name in target_component_names:
            info = classes.get(comp_name)
            file_path = info.file_path if info else ""
            layer = self._determine_layer(comp_name, knowledge_provider)

            affected_map[comp_name] = AffectedComponent(
                component_name=comp_name,
                file_path=file_path,
                layer=layer,
                impact_type="MODIFIED"
            )

            # 2. Transitive dependents (Downstream propagation)
            dependents = knowledge_provider.get_usages_for(comp_name)
            for dep in dependents:
                if dep not in affected_map:
                    dep_info = classes.get(dep)
                    dep_path = dep_info.file_path if dep_info else ""
                    dep_layer = self._determine_layer(dep, knowledge_provider)
                    affected_map[dep] = AffectedComponent(
                        component_name=dep,
                        file_path=dep_path,
                        layer=dep_layer,
                        impact_type="MODIFIED"
                    )

        return list(affected_map.values())

    def _determine_layer(self, class_name: str, provider: SemanticKnowledgeProvider) -> str:
        """Determines component layer via SemanticKnowledgeProvider."""
        node = provider.model.architecture_graph.nodes.get(class_name)
        if node:
            return node.layer
        return "UNKNOWN"
