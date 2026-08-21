"""
DartParserService Implementation (v1.0.0)
Implements the IDartParser contract using Lexer, TokenStream, SourceFile, and ASTBuilder.
"""

from __future__ import annotations
from typing import Dict, Any, List
from mobile_factory.contracts.parser_contract import IDartParser
from mobile_factory.core.context import ExecutionContext
from mobile_factory.parsers.source_file import SourceFile
from mobile_factory.parsers.lexer import Lexer
from mobile_factory.parsers.tokens import TokenStream, TokenType
from mobile_factory.parsers.context import ParserContext
from mobile_factory.parsers.ast_builder import ASTBuilder


class DartParserService(IDartParser):
    """
    Service: DartParserService

    Purpose:
        Parses Dart 3.x source code strings into strongly typed CompilationUnit AST nodes
        and extracts imports, class declarations, mixins, extensions, and enums.
    """

    def parse_source(
        self,
        source_code: str,
        context: ExecutionContext
    ) -> Dict[str, Any]:
        """
        Parses raw Dart source code into an AST symbol dictionary.

        Args:
            source_code: Raw Dart code string.
            context: Session execution context.

        Returns:
            Dict containing parsed AST representation and extracted symbols.
        """
        source_file = SourceFile(source_code)
        lexer = Lexer(source_file)
        tokens = lexer.tokenize()
        stream = TokenStream(tokens)
        parser_context = ParserContext(stream, source_file)
        builder = ASTBuilder(parser_context)

        compilation_unit = builder.parse_compilation_unit()

        if parser_context.diagnostics.has_errors:
            for diag in parser_context.diagnostics.items:
                context.add_diagnostic(str(diag))

        context.record_stage("DART_AST_PARSING", "COMPLETED")
        return compilation_unit.to_dict()

    def extract_imports(
        self,
        source_code: str
    ) -> List[str]:
        """
        Extracts all package and relative import directives from Dart source code.

        Args:
            source_code: Raw Dart code string.

        Returns:
            List of import URI strings.
        """
        source_file = SourceFile(source_code)
        lexer = Lexer(source_file)
        tokens = lexer.tokenize()
        stream = TokenStream(tokens)
        parser_context = ParserContext(stream, source_file)
        builder = ASTBuilder(parser_context)

        unit = builder.parse_compilation_unit()
        return [imp.uri for imp in unit.get_imports()]
