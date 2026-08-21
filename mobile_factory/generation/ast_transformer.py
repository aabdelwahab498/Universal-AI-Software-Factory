"""
AST Transformation Engine (v1.0.0)
Applies AST-aware node modifications, extracts interface abstractions, and adds class members.
"""

from __future__ import annotations
from typing import List, Optional
from mobile_factory.parsers.ast_nodes import (
    CompilationUnit, ClassDeclaration, MethodDeclaration, FieldDeclaration,
    InterfaceType, ImportDirective, ParameterDeclaration
)


class AstTransformationEngine:
    """Transformation engine modifying AST tree declarations programmatically."""

    def create_abstract_interface(
        self,
        interface_name: str,
        methods: List[MethodDeclaration]
    ) -> CompilationUnit:
        """Creates a new CompilationUnit containing an abstract interface declaration."""
        unit = CompilationUnit()
        abs_class = ClassDeclaration(
            name=interface_name,
            is_abstract=True,
            methods=methods
        )
        unit.declarations.append(abs_class)
        return unit

    def add_implements_interface(
        self,
        class_node: ClassDeclaration,
        interface_name: str
    ) -> ClassDeclaration:
        """Adds an implements interface relation to an existing ClassDeclaration AST node."""
        already_implements = any(i.name == interface_name for i in class_node.implements_types)
        if not already_implements:
            class_node.implements_types.append(InterfaceType(name=interface_name))
        return class_node

    def add_method_to_class(
        self,
        class_node: ClassDeclaration,
        method: MethodDeclaration
    ) -> ClassDeclaration:
        """Adds a new MethodDeclaration to an existing ClassDeclaration AST node."""
        already_exists = any(m.name == method.name for m in class_node.methods)
        if not already_exists:
            class_node.methods.append(method)
        return class_node
