"""
Semantic Model & Architecture Graph Data Structures (v1.0.0)
Defines strongly typed semantic representations, relationship edges, layer nodes, and semantic graphs for Dart codebases.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional


@dataclass
class TypeSemanticInfo:
    """Represents resolved semantic type information."""
    name: str = ""
    is_nullable: bool = False
    generic_arguments: List[TypeSemanticInfo] = field(default_factory=list)
    resolved_package_uri: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        """Serializes type semantic info to dictionary."""
        return {
            "name": self.name,
            "is_nullable": self.is_nullable,
            "generic_arguments": [g.to_dict() for g in self.generic_arguments],
            "resolved_package_uri": self.resolved_package_uri
        }


@dataclass
class FieldSemanticInfo:
    """Represents resolved semantic field metadata."""
    name: str = ""
    type_info: Optional[TypeSemanticInfo] = None
    is_final: bool = False
    is_static: bool = False
    annotations: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        """Serializes field semantic info to dictionary."""
        return {
            "name": self.name,
            "type_info": self.type_info.to_dict() if self.type_info else None,
            "is_final": self.is_final,
            "is_static": self.is_static,
            "annotations": self.annotations
        }


@dataclass
class MethodSemanticInfo:
    """Represents resolved semantic method/function metadata."""
    name: str = ""
    return_type: Optional[TypeSemanticInfo] = None
    parameters: List[FieldSemanticInfo] = field(default_factory=list)
    is_async: bool = False
    is_static: bool = False
    annotations: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        """Serializes method semantic info to dictionary."""
        return {
            "name": self.name,
            "return_type": self.return_type.to_dict() if self.return_type else None,
            "parameters": [p.to_dict() for p in self.parameters],
            "is_async": self.is_async,
            "is_static": self.is_static,
            "annotations": self.annotations
        }


@dataclass
class ClassSemanticInfo:
    """Represents rich semantic understanding of a class, mixin, extension, or enum."""
    name: str = ""
    kind: str = "CLASS"  # CLASS, SEALED_CLASS, ABSTRACT_CLASS, MIXIN, EXTENSION, ENUM, TYPEDEF
    file_path: str = ""
    is_abstract: bool = False
    is_sealed: bool = False
    extends_type: Optional[TypeSemanticInfo] = None
    implements_types: List[TypeSemanticInfo] = field(default_factory=list)
    mixin_types: List[TypeSemanticInfo] = field(default_factory=list)
    fields: List[FieldSemanticInfo] = field(default_factory=list)
    methods: List[MethodSemanticInfo] = field(default_factory=list)
    annotations: List[str] = field(default_factory=list)
    framework_signals: List[str] = field(default_factory=list)  # RIVERPOD, FREEZED, DIO, BLOC

    def to_dict(self) -> Dict[str, Any]:
        """Serializes class semantic info to dictionary."""
        return {
            "name": self.name,
            "kind": self.kind,
            "file_path": self.file_path,
            "is_abstract": self.is_abstract,
            "is_sealed": self.is_sealed,
            "extends_type": self.extends_type.to_dict() if self.extends_type else None,
            "implements_types": [t.to_dict() for t in self.implements_types],
            "mixin_types": [m.to_dict() for m in self.mixin_types],
            "fields_count": len(self.fields),
            "methods_count": len(self.methods),
            "annotations": self.annotations,
            "framework_signals": self.framework_signals
        }


@dataclass
class InheritanceRelation:
    """Represents an inheritance or implementation relationship between classes."""
    source_class: str
    target_class: str
    relation_type: str  # EXTENDS, IMPLEMENTS, WITH_MIXIN

    def to_dict(self) -> Dict[str, Any]:
        """Serializes inheritance relation to dictionary."""
        return {
            "source_class": self.source_class,
            "target_class": self.target_class,
            "relation_type": self.relation_type
        }


@dataclass
class DependencyRelation:
    """Represents a module or file import dependency relationship."""
    source_uri: str
    target_uri: str
    is_package_dependency: bool = False

    def to_dict(self) -> Dict[str, Any]:
        """Serializes dependency relation to dictionary."""
        return {
            "source_uri": self.source_uri,
            "target_uri": self.target_uri,
            "is_package_dependency": self.is_package_dependency
        }


@dataclass
class UsageRelation:
    """Represents field or method call usage relationships between classes."""
    caller_class: str
    target_class: str
    usage_kind: str  # METHOD_CALL, FIELD_USAGE, CONSTRUCTOR_CALL

    def to_dict(self) -> Dict[str, Any]:
        """Serializes usage relation to dictionary."""
        return {
            "caller_class": self.caller_class,
            "target_class": self.target_class,
            "usage_kind": self.usage_kind
        }


@dataclass
class ArchitectureNode:
    """Represents a semantic node assigned to an architectural layer."""
    node_id: str
    name: str
    layer: str  # PRESENTATION, DOMAIN, DATA, INFRASTRUCTURE
    semantic_kind: str
    framework_signals: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        """Serializes architecture node to dictionary."""
        return {
            "node_id": self.node_id,
            "name": self.name,
            "layer": self.layer,
            "semantic_kind": self.semantic_kind,
            "framework_signals": self.framework_signals
        }


@dataclass
class ArchitectureEdge:
    """Represents a directed dependency edge between architecture nodes."""
    source_id: str
    target_id: str
    edge_type: str  # DEPENDS_ON, EXTENDS, CALLS

    def to_dict(self) -> Dict[str, Any]:
        """Serializes architecture edge to dictionary."""
        return {
            "source_id": self.source_id,
            "target_id": self.target_id,
            "edge_type": self.edge_type
        }


@dataclass
class SemanticGraph:
    """Graph model representing architectural nodes, edges, and layer mappings."""
    nodes: Dict[str, ArchitectureNode] = field(default_factory=dict)
    edges: List[ArchitectureEdge] = field(default_factory=list)
    suggested_architecture: str = "UNKNOWN"

    def to_dict(self) -> Dict[str, Any]:
        """Serializes semantic graph to dictionary."""
        return {
            "nodes_count": len(self.nodes),
            "edges_count": len(self.edges),
            "suggested_architecture": self.suggested_architecture,
            "nodes": {k: v.to_dict() for k, v in self.nodes.items()},
            "edges": [e.to_dict() for e in self.edges]
        }


@dataclass
class SemanticProjectModel:
    """Unified semantic model representing complete understanding of a Dart/Flutter project codebase."""

    project_name: str
    classes: Dict[str, ClassSemanticInfo] = field(default_factory=dict)
    inheritance_relations: List[InheritanceRelation] = field(default_factory=list)
    dependency_relations: List[DependencyRelation] = field(default_factory=list)
    usage_relations: List[UsageRelation] = field(default_factory=list)
    detected_framework_signals: List[str] = field(default_factory=list)
    architecture_graph: SemanticGraph = field(default_factory=SemanticGraph)

    def to_dict(self) -> Dict[str, Any]:
        """Serializes semantic project model to dictionary."""
        return {
            "project_name": self.project_name,
            "classes_count": len(self.classes),
            "inheritance_relations_count": len(self.inheritance_relations),
            "dependency_relations_count": len(self.dependency_relations),
            "usage_relations_count": len(self.usage_relations),
            "detected_framework_signals": self.detected_framework_signals,
            "architecture_graph": self.architecture_graph.to_dict()
        }
