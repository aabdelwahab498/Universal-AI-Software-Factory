"""
SymbolResolver & TypeResolver Component (v1.0.0)
Resolves AST types and symbol references to strongly typed TypeSemanticInfo data structures.
"""

from __future__ import annotations
from typing import Optional, List
from mobile_factory.parsers.ast_nodes import InterfaceType, ClassDeclaration, ASTNode
from mobile_factory.models.semantic_models import TypeSemanticInfo
from mobile_factory.parsers.symbols import SymbolTable, Symbol


class TypeResolver:
    """Resolver engine resolving InterfaceType AST nodes to TypeSemanticInfo structures."""

    def resolve_type(self, ast_type: Optional[InterfaceType]) -> Optional[TypeSemanticInfo]:
        """Resolves an InterfaceType AST node to a TypeSemanticInfo dataclass."""
        if not ast_type:
            return None

        generic_args: List[TypeSemanticInfo] = []
        for arg in ast_type.type_arguments:
            resolved_arg = self.resolve_type(arg)
            if resolved_arg:
                generic_args.append(resolved_arg)

        return TypeSemanticInfo(
            name=ast_type.name,
            is_nullable=ast_type.is_nullable,
            generic_arguments=generic_args
        )


class SymbolResolver:
    """Resolver engine binding symbols across AST compilation units and symbol tables."""

    def __init__(self, type_resolver: Optional[TypeResolver] = None) -> None:
        self.type_resolver = type_resolver or TypeResolver()

    def resolve_class_type(
        self,
        class_node: ClassDeclaration,
        symbol_table: SymbolTable
    ) -> Optional[Symbol]:
        """Looks up class symbol in symbol_table."""
        return symbol_table.lookup_global(class_node.name)
