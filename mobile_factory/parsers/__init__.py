"""
Mobile Factory Parsers Package (v1.0.0)
Exposes Dart 3.x AST parsers, lexers, AST nodes, symbol models, diagnostics, and parser services.
"""

from __future__ import annotations

from mobile_factory.parsers.tokens import TokenType, Token, TokenStream
from mobile_factory.parsers.source_file import SourceLocation, SourceFile, SourceMap
from mobile_factory.parsers.ast_nodes import (
    ASTNode, Annotation, ImportDirective, ExportDirective, LibraryDirective, PartDirective,
    InterfaceType, RecordType, GenericParameter, ParameterDeclaration, FieldDeclaration,
    VariableDeclaration, ConstructorDeclaration, MethodDeclaration, FunctionDeclaration,
    ClassDeclaration, MixinDeclaration, ExtensionDeclaration, ExtensionTypeDeclaration,
    EnumDeclaration, TypedefDeclaration, Expression, Literal, Statement, Pattern,
    SwitchExpression, IfElement, CollectionElement, CompilationUnit
)
from mobile_factory.parsers.symbols import (
    SymbolKind, TypeReference, Reference, Symbol, Scope, SymbolTable, Namespace, ImportResolver
)
from mobile_factory.parsers.diagnostics import ParserDiagnostic, ParserDiagnostics, ErrorRecovery
from mobile_factory.parsers.context import ParserContext, NodeFactory
from mobile_factory.parsers.lexer import Lexer
from mobile_factory.parsers.ast_builder import ASTBuilder
from mobile_factory.parsers.parser_service import DartParserService

__all__ = [
    # Tokens
    "TokenType",
    "Token",
    "TokenStream",
    # Source
    "SourceLocation",
    "SourceFile",
    "SourceMap",
    # AST Nodes
    "ASTNode",
    "Annotation",
    "ImportDirective",
    "ExportDirective",
    "LibraryDirective",
    "PartDirective",
    "InterfaceType",
    "RecordType",
    "GenericParameter",
    "ParameterDeclaration",
    "FieldDeclaration",
    "VariableDeclaration",
    "ConstructorDeclaration",
    "MethodDeclaration",
    "FunctionDeclaration",
    "ClassDeclaration",
    "MixinDeclaration",
    "ExtensionDeclaration",
    "ExtensionTypeDeclaration",
    "EnumDeclaration",
    "TypedefDeclaration",
    "Expression",
    "Literal",
    "Statement",
    "Pattern",
    "SwitchExpression",
    "IfElement",
    "CollectionElement",
    "CompilationUnit",
    # Symbols
    "SymbolKind",
    "TypeReference",
    "Reference",
    "Symbol",
    "Scope",
    "SymbolTable",
    "Namespace",
    "ImportResolver",
    # Diagnostics
    "ParserDiagnostic",
    "ParserDiagnostics",
    "ErrorRecovery",
    # Context & Builder
    "ParserContext",
    "NodeFactory",
    "Lexer",
    "ASTBuilder",
    "DartParserService",
]
