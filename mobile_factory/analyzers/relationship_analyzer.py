"""
Class & Method Relationship Analyzers (v1.0.0)
Analyzes composition, field usage, and method invocation relations between class symbols.
"""

from __future__ import annotations
from typing import List, Dict
from mobile_factory.models.semantic_models import UsageRelation, ClassSemanticInfo


class ClassRelationshipAnalyzer:
    """Analyzer discovering field composition and type usage relationships."""

    def analyze_relationships(self, classes: Dict[str, ClassSemanticInfo]) -> List[UsageRelation]:
        """Scans class field types to discover composition usage relations."""
        usage_relations: List[UsageRelation] = []

        class_names = set(classes.keys())
        for class_name, info in classes.items():
            for field in info.fields:
                if field.type_info and field.type_info.name in class_names:
                    usage_relations.append(UsageRelation(
                        caller_class=class_name,
                        target_class=field.type_info.name,
                        usage_kind="FIELD_USAGE"
                    ))

        return usage_relations


class MethodRelationshipAnalyzer:
    """Analyzer discovering method invocation and parameter usage relationships."""

    def analyze_method_usages(self, classes: Dict[str, ClassSemanticInfo]) -> List[UsageRelation]:
        """Scans method parameter types to discover parameter usage relations."""
        usage_relations: List[UsageRelation] = []
        class_names = set(classes.keys())

        for class_name, info in classes.items():
            for method in info.methods:
                for param in method.parameters:
                    if param.type_info and param.type_info.name in class_names:
                        usage_relations.append(UsageRelation(
                            caller_class=class_name,
                            target_class=param.type_info.name,
                            usage_kind="METHOD_CALL"
                        ))

        return usage_relations
