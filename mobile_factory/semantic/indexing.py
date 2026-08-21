"""
Semantic Indexing & Fast Lookup Architecture (v1.0.0)
Defines O(1) symbol lookup indices, dependency lookup indices, and consolidated SemanticIndex structures.
"""

from __future__ import annotations
from typing import Dict, Any, List, Set, Optional
from mobile_factory.models.semantic_models import SemanticProjectModel, ClassSemanticInfo


class SymbolIndex:
    """Fast O(1) index for looking up class and member symbols by name and kind."""

    def __init__(self) -> None:
        self._symbols_by_name: Dict[str, ClassSemanticInfo] = {}
        self._symbols_by_kind: Dict[str, List[ClassSemanticInfo]] = {}

    def build_index(self, model: SemanticProjectModel) -> None:
        """Indexes all classes in the semantic model."""
        self._symbols_by_name.clear()
        self._symbols_by_kind.clear()

        for name, info in model.classes.items():
            self._symbols_by_name[name] = info
            kind = info.kind
            if kind not in self._symbols_by_kind:
                self._symbols_by_kind[kind] = []
            self._symbols_by_kind[kind].append(info)

    def lookup_symbol(self, name: str) -> Optional[ClassSemanticInfo]:
        """O(1) lookup for class by name."""
        return self._symbols_by_name.get(name)

    def lookup_by_kind(self, kind: str) -> List[ClassSemanticInfo]:
        """Returns all classes of a specific kind (e.g. CLASS, SEALED_CLASS, MIXIN)."""
        return self._symbols_by_kind.get(kind, [])


class DependencyIndex:
    """Fast index mapping callers <-> callees and importers <-> importees."""

    def __init__(self) -> None:
        self._dependents_map: Dict[str, Set[str]] = {}
        self._dependencies_map: Dict[str, Set[str]] = {}

    def build_index(self, model: SemanticProjectModel) -> None:
        """Indexes inheritance and usage relations."""
        self._dependents_map.clear()
        self._dependencies_map.clear()

        # Inheritance relations
        for rel in model.inheritance_relations:
            sub = rel.source_class
            base = rel.target_class

            if base not in self._dependents_map:
                self._dependents_map[base] = set()
            self._dependents_map[base].add(sub)

            if sub not in self._dependencies_map:
                self._dependencies_map[sub] = set()
            self._dependencies_map[sub].add(base)

        # Usage relations
        for usage in model.usage_relations:
            caller = usage.caller_class
            target = usage.target_class

            if target not in self._dependents_map:
                self._dependents_map[target] = set()
            self._dependents_map[target].add(caller)

            if caller not in self._dependencies_map:
                self._dependencies_map[caller] = set()
            self._dependencies_map[caller].add(target)

    def get_dependents(self, class_name: str) -> List[str]:
        """Returns sorted list of classes that depend on class_name (Who depends on X?)."""
        return sorted(list(self._dependents_map.get(class_name, set())))

    def get_dependencies(self, class_name: str) -> List[str]:
        """Returns sorted list of classes that class_name depends on (What does X depend on?)."""
        return sorted(list(self._dependencies_map.get(class_name, set())))


class SemanticIndex:
    """Consolidated semantic index wrapping SymbolIndex and DependencyIndex."""

    def __init__(self) -> None:
        self.symbol_index = SymbolIndex()
        self.dependency_index = DependencyIndex()

    def build(self, model: SemanticProjectModel) -> None:
        """Builds both symbol and dependency indices."""
        self.symbol_index.build_index(model)
        self.dependency_index.build_index(model)
