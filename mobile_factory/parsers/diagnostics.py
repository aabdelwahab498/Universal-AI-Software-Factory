"""
Parser Diagnostics & Error Recovery Architecture (v1.0.0)
Defines diagnostic tracking and error recovery mechanisms during syntax parsing.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import List, Set
from mobile_factory.parsers.tokens import TokenStream, TokenType


@dataclass
class ParserDiagnostic:
    """Represents a syntax error, warning, or diagnostic item encountered during parsing."""

    severity: str  # ERROR, WARNING, INFO
    message: str
    line: int
    column: int
    offset: int

    def __str__(self) -> str:
        return f"[{self.severity}] L{self.line}:C{self.column} — {self.message}"


class ParserDiagnostics:
    """Diagnostic collection tracking parsing syntax errors and warnings."""

    def __init__(self) -> None:
        self.items: List[ParserDiagnostic] = []

    def add_error(self, message: str, line: int, column: int, offset: int) -> None:
        """Appends an error diagnostic."""
        self.items.append(ParserDiagnostic("ERROR", message, line, column, offset))

    def add_warning(self, message: str, line: int, column: int, offset: int) -> None:
        """Appends a warning diagnostic."""
        self.items.append(ParserDiagnostic("WARNING", message, line, column, offset))

    @property
    def has_errors(self) -> bool:
        """Returns True if any error diagnostics were recorded."""
        return any(d.severity == "ERROR" for d in self.items)


class ErrorRecovery:
    """Error recovery engine advancing token streams past syntax errors to synchronization tokens."""

    SYNCHRONIZATION_TOKENS: Set[TokenType] = {
        TokenType.SEMICOLON,
        TokenType.RBRACE,
        TokenType.KEYWORD_CLASS,
        TokenType.KEYWORD_MIXIN,
        TokenType.KEYWORD_EXTENSION,
        TokenType.KEYWORD_ENUM,
        TokenType.KEYWORD_TYPEDEF,
        TokenType.KEYWORD_IMPORT,
        TokenType.KEYWORD_EXPORT,
        TokenType.EOF
    }

    def synchronize(self, stream: TokenStream) -> None:
        """Advances token stream until reaching a safe synchronization boundary."""
        stream.advance()
        while not stream.is_at_end:
            if stream.current.type in self.SYNCHRONIZATION_TOKENS:
                if stream.current.type == TokenType.SEMICOLON:
                    stream.advance()
                return
            stream.advance()
