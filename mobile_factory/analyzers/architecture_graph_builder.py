"""
ArchitectureGraphBuilder Component (v1.0.0)
Maps semantic class nodes into architectural layers (Presentation, Domain, Data, Infrastructure) and builds SemanticGraph.
"""

from __future__ import annotations
from typing import Dict, List
from mobile_factory.models.semantic_models import (
    ClassSemanticInfo, ArchitectureNode, ArchitectureEdge, SemanticGraph, InheritanceRelation
)


class ArchitectureGraphBuilder:
    """Builder engine categorizing classes into Clean Architecture layers and constructing SemanticGraph."""

    def build_graph(
        self,
        classes: Dict[str, ClassSemanticInfo],
        inheritance_relations: List[InheritanceRelation]
    ) -> SemanticGraph:
        """Constructs a SemanticGraph by mapping classes into architectural layers."""
        graph = SemanticGraph()

        # 1. Map classes to ArchitectureNodes
        for class_name, info in classes.items():
            layer = self._classify_layer(info)
            node = ArchitectureNode(
                node_id=class_name,
                name=class_name,
                layer=layer,
                semantic_kind=info.kind,
                framework_signals=info.framework_signals
            )
            graph.nodes[class_name] = node

        # 2. Map inheritance relations to ArchitectureEdges
        for rel in inheritance_relations:
            if rel.source_class in graph.nodes and rel.target_class in graph.nodes:
                graph.edges.append(ArchitectureEdge(
                    source_id=rel.source_class,
                    target_id=rel.target_class,
                    edge_type=rel.relation_type
                ))

        # 3. Determine overall architecture classification
        layers_present = {n.layer for n in graph.nodes.values()}
        if "DOMAIN" in layers_present and "DATA" in layers_present and "PRESENTATION" in layers_present:
            graph.suggested_architecture = "CLEAN_ARCHITECTURE"
        elif "PRESENTATION" in layers_present and "DATA" in layers_present:
            graph.suggested_architecture = "MVVM"

        return graph

    def _classify_layer(self, info: ClassSemanticInfo) -> str:
        """Determines the architectural layer of a class based on path and annotations."""
        path_lower = info.file_path.lower()
        signals_set = set(info.framework_signals)

        # Presentation layer signals
        if "presentation" in path_lower or "ui" in path_lower or "views" in path_lower or "BLOC" in signals_set or "RIVERPOD" in signals_set:
            return "PRESENTATION"

        # Data layer signals
        if "data" in path_lower or "repositories" in path_lower or "dtos" in path_lower or "DIO" in signals_set:
            return "DATA"

        # Domain layer signals
        if "domain" in path_lower or "entities" in path_lower or "usecases" in path_lower or "FREEZED" in signals_set:
            return "DOMAIN"

        # Infrastructure layer signals
        if "infrastructure" in path_lower or "network" in path_lower or "services" in path_lower:
            return "INFRASTRUCTURE"

        # Default heuristic based on class name suffix
        name_lower = info.name.lower()
        if name_lower.endswith(("widget", "page", "screen", "view", "notifier", "bloc", "cubit")):
            return "PRESENTATION"
        if name_lower.endswith(("dto", "model", "dao", "api", "remote_datasource")):
            return "DATA"
        if name_lower.endswith(("entity", "usecase", "repository")):
            return "DOMAIN"

        return "INFRASTRUCTURE"
