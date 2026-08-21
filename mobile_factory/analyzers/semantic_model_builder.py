"""
SemanticModelBuilder Component (v1.0.0)
Assembles resolved symbols, relations, framework signals, and architecture graphs into SemanticProjectModel objects.
"""

from __future__ import annotations
from typing import Dict, List, Any, Optional
from mobile_factory.models.semantic_models import (
    SemanticProjectModel, ClassSemanticInfo, FieldSemanticInfo, MethodSemanticInfo,
    TypeSemanticInfo, InheritanceRelation, DependencyRelation, UsageRelation, SemanticGraph
)
from mobile_factory.analyzers.symbol_resolver import TypeResolver
from mobile_factory.analyzers.inheritance_analyzer import InheritanceAnalyzer
from mobile_factory.analyzers.dependency_analyzer import DependencyAnalyzer
from mobile_factory.analyzers.relationship_analyzer import ClassRelationshipAnalyzer, MethodRelationshipAnalyzer
from mobile_factory.analyzers.architecture_graph_builder import ArchitectureGraphBuilder


class SemanticModelBuilder:
    """Builder component extracting semantic models and framework signals from parsed AST unit dicts."""

    FRAMEWORK_SIGNALS_MAP = {
        "@riverpod": "RIVERPOD",
        "@freezed": "FREEZED",
        "@JsonSerializable": "FREEZED",
        "@RestApi": "DIO",
        "Bloc": "BLOC",
        "Cubit": "BLOC"
    }

    def __init__(
        self,
        type_resolver: Optional[TypeResolver] = None,
        inheritance_analyzer: Optional[InheritanceAnalyzer] = None,
        dependency_analyzer: Optional[DependencyAnalyzer] = None,
        relationship_analyzer: Optional[ClassRelationshipAnalyzer] = None,
        graph_builder: Optional[ArchitectureGraphBuilder] = None
    ) -> None:
        self.type_resolver = type_resolver or TypeResolver()
        self.inheritance_analyzer = inheritance_analyzer or InheritanceAnalyzer()
        self.dependency_analyzer = dependency_analyzer or DependencyAnalyzer()
        self.relationship_analyzer = relationship_analyzer or ClassRelationshipAnalyzer()
        self.method_relationship_analyzer = MethodRelationshipAnalyzer()
        self.graph_builder = graph_builder or ArchitectureGraphBuilder()

    def build_project_model(
        self,
        project_name: str,
        file_unit_dicts: Dict[str, Dict[str, Any]]
    ) -> SemanticProjectModel:
        """Assembles compilation unit dictionaries into a unified SemanticProjectModel."""
        classes: Dict[str, ClassSemanticInfo] = {}
        all_signals: set = set()

        # 1. Process compilation unit AST dicts to extract ClassSemanticInfo objects
        for file_path, unit_dict in file_unit_dicts.items():
            declarations = unit_dict.get("declarations", [])
            for decl in declarations:
                node_type = decl.get("node_type")
                if node_type in ["ClassDeclaration", "MixinDeclaration", "ExtensionDeclaration", "EnumDeclaration"]:
                    class_info = self._build_class_info(decl, file_path)
                    classes[class_info.name] = class_info
                    all_signals.update(class_info.framework_signals)

        # 2. Analyze inheritance relations
        unit_list = list(file_unit_dicts.values())
        inheritance_relations = self.inheritance_analyzer.analyze_inheritance(unit_list)

        # 3. Analyze import dependencies
        dependency_relations = self.dependency_analyzer.analyze(file_unit_dicts)

        # 4. Analyze class usage relations
        usage_relations = self.relationship_analyzer.analyze_relationships(classes)
        method_usages = self.method_relationship_analyzer.analyze_method_usages(classes)
        all_usages = usage_relations + method_usages

        # 5. Build Architecture Graph
        graph = self.graph_builder.build_graph(classes, inheritance_relations)

        return SemanticProjectModel(
            project_name=project_name,
            classes=classes,
            inheritance_relations=inheritance_relations,
            dependency_relations=dependency_relations,
            usage_relations=all_usages,
            detected_framework_signals=sorted(list(all_signals)),
            architecture_graph=graph
        )

    def _build_class_info(self, decl: Dict[str, Any], file_path: str) -> ClassSemanticInfo:
        """Converts AST class dictionary into ClassSemanticInfo."""
        name = decl.get("name") or "AnonymousExtension"
        kind = decl.get("node_type", "CLASS").upper().replace("DECLARATION", "")

        annots_raw = decl.get("annotations", [])
        annots = [a.get("name", "") for a in annots_raw if isinstance(a, dict)]

        # Extract framework signals
        signals = set()
        for a in annots:
            if a in self.FRAMEWORK_SIGNALS_MAP:
                signals.add(self.FRAMEWORK_SIGNALS_MAP[a])

        extends_type = None
        ext_dict = decl.get("extends_type")
        if ext_dict and isinstance(ext_dict, dict):
            extends_type = TypeSemanticInfo(name=ext_dict.get("name", ""))
            if ext_dict.get("name") in ["Bloc", "Cubit"]:
                signals.add("BLOC")

        implements_types = []
        for imp in decl.get("implements_types", []):
            if isinstance(imp, dict) and imp.get("name"):
                implements_types.append(TypeSemanticInfo(name=imp["name"]))

        mixin_types = []
        for mix in decl.get("mixin_types", []):
            if isinstance(mix, dict) and mix.get("name"):
                mixin_types.append(TypeSemanticInfo(name=mix["name"]))

        # Fields
        fields = []
        for f in decl.get("fields", []):
            if isinstance(f, dict):
                f_type = None
                if f.get("type_annotation") and isinstance(f["type_annotation"], dict):
                    f_type = TypeSemanticInfo(name=f["type_annotation"].get("name", ""))
                fields.append(FieldSemanticInfo(
                    name=f.get("name", ""),
                    type_info=f_type,
                    is_final=f.get("is_final", False),
                    is_static=f.get("is_static", False)
                ))

        # Methods
        methods = []
        for m in decl.get("methods", []):
            if isinstance(m, dict):
                m_ret = None
                if m.get("return_type") and isinstance(m["return_type"], dict):
                    m_ret = TypeSemanticInfo(name=m["return_type"].get("name", ""))
                methods.append(MethodSemanticInfo(
                    name=m.get("name", ""),
                    return_type=m_ret,
                    is_static=m.get("is_static", False)
                ))

        return ClassSemanticInfo(
            name=name,
            kind=kind,
            file_path=file_path,
            is_abstract=decl.get("is_abstract", False),
            is_sealed=decl.get("is_sealed", False),
            extends_type=extends_type,
            implements_types=implements_types,
            mixin_types=mixin_types,
            fields=fields,
            methods=methods,
            annotations=annots,
            framework_signals=sorted(list(signals))
        )
