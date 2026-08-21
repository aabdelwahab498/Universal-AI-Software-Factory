"""
Semantic Query Engine (v1.0.0)
Exposes rich query APIs for querying symbol declarations, dependencies, usages, inheritance chains, and architecture layers.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.models.semantic_models import (
    SemanticProjectModel, ClassSemanticInfo, DependencyRelation, InheritanceRelation, UsageRelation, ArchitectureNode
)
from mobile_factory.semantic.indexing import SemanticIndex


class SemanticQueryEngine:
    """Query engine providing high-level semantic search and dependency inspection APIs."""

    def __init__(self, model: SemanticProjectModel) -> None:
        self.model = model
        self.index = SemanticIndex()
        self.index.build(model)

    def find_class(self, class_name: str) -> Optional[ClassSemanticInfo]:
        """Finds class semantic metadata by name."""
        return self.index.symbol_index.lookup_symbol(class_name)

    def find_usages(self, target_class_name: str) -> List[str]:
        """Finds all classes that depend on or call target_class_name (e.g. Who depends on UserRepository?)."""
        return self.index.dependency_index.get_dependents(target_class_name)

    def find_dependencies(self, class_name: str) -> List[str]:
        """Finds all classes that class_name depends on."""
        return self.index.dependency_index.get_dependencies(class_name)

    def find_implementations(self, interface_name: str) -> List[str]:
        """Finds all classes that implement or extend interface_name."""
        implementations: List[str] = []
        for rel in self.model.inheritance_relations:
            if rel.target_class == interface_name:
                implementations.append(rel.source_class)
        return sorted(implementations)

    def find_inheritance_chain(self, class_name: str) -> List[str]:
        """Traverses and returns ordered inheritance chain for class_name."""
        chain: List[str] = [class_name]
        curr = class_name
        visited = {class_name}

        while True:
            parent = None
            for rel in self.model.inheritance_relations:
                if rel.source_class == curr and rel.relation_type == "EXTENDS":
                    parent = rel.target_class
                    break
            if parent and parent not in visited:
                chain.append(parent)
                visited.add(parent)
                curr = parent
            else:
                break

        return chain

    def find_architecture_layer(self, layer_name: str) -> List[ArchitectureNode]:
        """Finds all architecture nodes belonging to a specific layer (PRESENTATION, DOMAIN, DATA, INFRASTRUCTURE)."""
        layer_upper = layer_name.upper()
        matching_nodes: List[ArchitectureNode] = []
        for node in self.model.architecture_graph.nodes.values():
            if node.layer == layer_upper:
                matching_nodes.append(node)
        return matching_nodes

    def find_framework_signals(self, signal_name: str) -> List[ClassSemanticInfo]:
        """Finds all classes decorated with or emitting a specific framework signal (e.g. RIVERPOD, FREEZED, DIO, BLOC)."""
        signal_upper = signal_name.upper()
        matching_classes: List[ClassSemanticInfo] = []
        for info in self.model.classes.values():
            if signal_upper in info.framework_signals:
                matching_classes.append(info)
        return matching_classes
