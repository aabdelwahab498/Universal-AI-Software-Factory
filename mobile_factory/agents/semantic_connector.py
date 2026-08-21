"""
Semantic Intelligence Connector Infrastructure (v1.0.0)
Exposes project semantic model queries to AI agents without granting direct raw file access.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.models.semantic_models import (
    SemanticProjectModel, ClassSemanticInfo, ArchitectureNode
)
from mobile_factory.semantic.query_engine import SemanticQueryEngine
from mobile_factory.semantic.confidence import ConfidenceEvaluator, ConfidenceScore


class SemanticKnowledgeProvider:
    """
    Knowledge Provider: SemanticKnowledgeProvider

    Purpose:
        Serves as the exclusive semantic intelligence gateway for AI Agents.
        Agents query classes, dependencies, architecture layers, framework signals,
        and confidence scores through this provider without directly inspecting raw filesystem files.
    """

    def __init__(
        self,
        model: SemanticProjectModel,
        query_engine: Optional[SemanticQueryEngine] = None,
        confidence_evaluator: Optional[ConfidenceEvaluator] = None
    ) -> None:
        self.model = model
        self.query_engine = query_engine or SemanticQueryEngine(model)
        self.confidence_evaluator = confidence_evaluator or ConfidenceEvaluator()

    def get_project_name(self) -> str:
        """Returns the project name."""
        return self.model.project_name

    def get_classes(self) -> Dict[str, ClassSemanticInfo]:
        """Returns dictionary of all discovered class semantic objects."""
        return self.model.classes

    def get_class_info(self, class_name: str) -> Optional[ClassSemanticInfo]:
        """Queries metadata for a specific class by name."""
        return self.query_engine.find_class(class_name)

    def get_usages_for(self, class_name: str) -> List[str]:
        """Returns list of classes that depend on class_name (Who depends on X?)."""
        return self.query_engine.find_usages(class_name)

    def get_dependencies_for(self, class_name: str) -> List[str]:
        """Returns list of classes that class_name depends on."""
        return self.query_engine.find_dependencies(class_name)

    def get_implementations_of(self, interface_name: str) -> List[str]:
        """Returns list of concrete subclasses or implementations of interface_name."""
        return self.query_engine.find_implementations(interface_name)

    def get_layer_nodes(self, layer_name: str) -> List[ArchitectureNode]:
        """Returns architecture nodes belonging to a layer (PRESENTATION, DOMAIN, DATA, INFRASTRUCTURE)."""
        return self.query_engine.find_architecture_layer(layer_name)

    def get_framework_signals(self) -> List[str]:
        """Returns all detected framework signals across the project (RIVERPOD, FREEZED, DIO, BLOC)."""
        return self.model.detected_framework_signals

    def get_architecture_confidence(self) -> ConfidenceScore:
        """Evaluates and returns confidence score for inferred architecture pattern."""
        layer_counts: Dict[str, int] = {}
        for node in self.model.architecture_graph.nodes.values():
            layer_counts[node.layer] = layer_counts.get(node.layer, 0) + 1
        return self.confidence_evaluator.evaluate_architecture_confidence(
            self.model.architecture_graph.suggested_architecture,
            layer_counts,
            len(self.model.classes)
        )


class SemanticContextResolver:
    """Resolver engine preparing semantic context payloads for AI Agent prompt templates."""

    def __init__(self, provider: SemanticKnowledgeProvider) -> None:
        self.provider = provider

    def resolve_context_for_agent(self, requested_topics: List[str]) -> Dict[str, Any]:
        """Resolves structured context dictionary based on topics requested by an agent."""
        context_payload: Dict[str, Any] = {
            "project_name": self.provider.get_project_name(),
            "suggested_architecture": self.provider.model.architecture_graph.suggested_architecture,
            "framework_signals": self.provider.get_framework_signals()
        }

        if "classes" in requested_topics:
            context_payload["classes_summary"] = [c.name for c in self.provider.get_classes().values()]

        if "architecture" in requested_topics:
            context_payload["layers"] = {
                "presentation": [n.name for n in self.provider.get_layer_nodes("PRESENTATION")],
                "domain": [n.name for n in self.provider.get_layer_nodes("DOMAIN")],
                "data": [n.name for n in self.provider.get_layer_nodes("DATA")],
                "infrastructure": [n.name for n in self.provider.get_layer_nodes("INFRASTRUCTURE")]
            }

        return context_payload
