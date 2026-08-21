"""
ParserContext & NodeFactory Component (v1.0.0)
Maintains parser execution state and provides factory instantiation methods for AST nodes.
"""

from __future__ import annotations
from typing import Optional, List
from mobile_factory.parsers.tokens import TokenStream
from mobile_factory.parsers.source_file import SourceFile, SourceMap
from mobile_factory.parsers.symbols import SymbolTable, Scope
from mobile_factory.parsers.diagnostics import ParserDiagnostics
from mobile_factory.parsers.ast_nodes import (
    CompilationUnit, ClassDeclaration, MethodDeclaration, FieldDeclaration,
    ConstructorDeclaration, ImportDirective, InterfaceType, GenericParameter, Annotation
)


class ParserContext:
    """Parser execution context managing tokens, source maps, diagnostics, and scopes."""

    def __init__(
        self,
        stream: TokenStream,
        source_file: SourceFile,
        symbol_table: Optional[SymbolTable] = None
    ) -> None:
        self.stream = stream
        self.source_file = source_file
        self.source_map = SourceMap(source_file)
        self.diagnostics = ParserDiagnostics()
        self.symbol_table = symbol_table or SymbolTable()
        self.current_scope = self.symbol_table.global_scope

    def push_scope(self, name: str) -> Scope:
        """Creates and pushes a new child scope."""
        self.current_scope = self.symbol_table.create_scope(name, self.current_scope)
        return self.current_scope

    def pop_scope(self) -> Scope:
        """Pops current scope back to parent scope."""
        if self.current_scope.parent:
            self.current_scope = self.current_scope.parent
        return self.current_scope


class NodeFactory:
    """Factory helper providing methods to construct strongly typed AST nodes."""

    @staticmethod
    def create_compilation_unit(path: Optional[str] = None) -> CompilationUnit:
        """Constructs an empty CompilationUnit node."""
        return CompilationUnit(path=path)

    @staticmethod
    def create_class(
        name: str,
        is_abstract: bool = False,
        is_sealed: bool = False,
        extends_type: Optional[InterfaceType] = None,
        annotations: Optional[List[Annotation]] = None
    ) -> ClassDeclaration:
        """Constructs a ClassDeclaration AST node."""
        return ClassDeclaration(
            name=name,
            is_abstract=is_abstract,
            is_sealed=is_sealed,
            extends_type=extends_type,
            annotations=annotations or []
        )

    @staticmethod
    def create_interface_type(name: str, is_nullable: bool = False) -> InterfaceType:
        """Constructs an InterfaceType AST node."""
        return InterfaceType(name=name, is_nullable=is_nullable)
