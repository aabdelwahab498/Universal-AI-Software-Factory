"""
InheritanceAnalyzer Component (v1.0.0)
Analyzes class hierarchy graphs (extends, implements, with mixins) across parsed compilation units.
"""

from __future__ import annotations
from typing import List, Dict
from mobile_factory.parsers.ast_nodes import CompilationUnit, ClassDeclaration
from mobile_factory.models.semantic_models import InheritanceRelation


class InheritanceAnalyzer:
    """Analyzer component extracting class hierarchy inheritance relations."""

    def analyze_inheritance(self, unit_dicts: List[Dict[str, str]]) -> List[InheritanceRelation]:
        """Analyzes compilation units and returns list of InheritanceRelations."""
        relations: List[InheritanceRelation] = []

        for unit in unit_dicts:
            declarations = unit.get("declarations", [])
            for decl in declarations:
                if decl.get("node_type") == "ClassDeclaration":
                    class_name = decl.get("name", "")
                    extends = decl.get("extends_type")
                    if extends and extends.get("name"):
                        relations.append(InheritanceRelation(
                            source_class=class_name,
                            target_class=extends["name"],
                            relation_type="EXTENDS"
                        ))

                    implements_list = decl.get("implements_types", [])
                    for impl in implements_list:
                        if impl and impl.get("name"):
                            relations.append(InheritanceRelation(
                                source_class=class_name,
                                target_class=impl["name"],
                                relation_type="IMPLEMENTS"
                            ))

                    mixin_list = decl.get("mixin_types", [])
                    for mix in mixin_list:
                        if mix and mix.get("name"):
                            relations.append(InheritanceRelation(
                                source_class=class_name,
                                target_class=mix["name"],
                                relation_type="WITH_MIXIN"
                            ))

        return relations
