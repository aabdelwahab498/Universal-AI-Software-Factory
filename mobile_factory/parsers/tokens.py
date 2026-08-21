"""
Dart Token & TokenStream Architecture (v1.0.0)
Defines token types, token structures, and token stream navigation buffers for Dart 3.x lexical analysis.
"""

from __future__ import annotations
from enum import Enum, auto
from dataclasses import dataclass
from typing import List, Optional


class TokenType(Enum):
    """Enumeration of Dart 3.x token categories."""

    # Special Tokens
    EOF = auto()
    ERROR = auto()
    COMMENT = auto()

    # Identifiers & Keywords
    IDENTIFIER = auto()
    ANNOTATION = auto()  # @override, @freezed, etc.

    # Keywords
    KEYWORD_CLASS = auto()
    KEYWORD_ABSTRACT = auto()
    KEYWORD_SEALED = auto()
    KEYWORD_FINAL = auto()
    KEYWORD_BASE = auto()
    KEYWORD_INTERFACE = auto()
    KEYWORD_MIXIN = auto()
    KEYWORD_EXTENSION = auto()
    KEYWORD_TYPE = auto()
    KEYWORD_ENUM = auto()
    KEYWORD_TYPEDEF = auto()
    KEYWORD_IMPORT = auto()
    KEYWORD_EXPORT = auto()
    KEYWORD_LIBRARY = auto()
    KEYWORD_PART = auto()
    KEYWORD_OF = auto()
    KEYWORD_AS = auto()
    KEYWORD_SHOW = auto()
    KEYWORD_HIDE = auto()
    KEYWORD_EXTENDS = auto()
    KEYWORD_IMPLEMENTS = auto()
    KEYWORD_WITH = auto()
    KEYWORD_ON = auto()
    KEYWORD_FACTORY = auto()
    KEYWORD_CONST = auto()
    KEYWORD_FINAL_VAR = auto()
    KEYWORD_VAR = auto()
    KEYWORD_LATE = auto()
    KEYWORD_REQUIRED = auto()
    KEYWORD_STATIC = auto()
    KEYWORD_GET = auto()
    KEYWORD_SET = auto()
    KEYWORD_ASYNC = auto()
    KEYWORD_AWAIT = auto()
    KEYWORD_YIELD = auto()
    KEYWORD_IF = auto()
    KEYWORD_ELSE = auto()
    KEYWORD_SWITCH = auto()
    KEYWORD_CASE = auto()
    KEYWORD_DEFAULT = auto()
    KEYWORD_RETURN = auto()
    KEYWORD_VOID = auto()
    KEYWORD_TRUE = auto()
    KEYWORD_FALSE = auto()
    KEYWORD_NULL = auto()

    # Literals
    LITERAL_INT = auto()
    LITERAL_DOUBLE = auto()
    LITERAL_STRING = auto()

    # Punctuation & Delimiters
    LPAREN = auto()       # (
    RPAREN = auto()       # )
    LBRACE = auto()       # {
    RBRACE = auto()       # }
    LBRACKET = auto()     # [
    RBRACKET = auto()     # ]
    SEMICOLON = auto()    # ;
    COMMA = auto()        # ,
    DOT = auto()          # .
    COLON = auto()        # :
    QUESTION = auto()     # ?
    BANG = auto()         # !
    ARROW = auto()        # =>
    HASH = auto()         # #

    # Operators
    ASSIGN = auto()       # =
    EQ = auto()           # ==
    NEQ = auto()          # !=
    LT = auto()           # <
    GT = auto()           # >
    LTE = auto()          # <=
    GTE = auto()          # >=
    PLUS = auto()         # +
    MINUS = auto()        # -
    STAR = auto()         # *
    SLASH = auto()        # /
    PERCENT = auto()      # %
    AND = auto()          # &&
    OR = auto()           # ||


@dataclass(frozen=True)
class Token:
    """Represents a lexical token emitted by the Dart Lexer."""

    type: TokenType
    lexeme: str
    line: int
    column: int
    offset: int

    def __str__(self) -> str:
        return f"Token({self.type.name}, '{self.lexeme}', L{self.line}:C{self.column})"


class TokenStream:
    """Navigation buffer over a list of tokens."""

    def __init__(self, tokens: List[Token]) -> None:
        self._tokens = tokens
        self._position = 0

    @property
    def current(self) -> Token:
        """Returns the current token without advancing."""
        if self._position < len(self._tokens):
            return self._tokens[self._position]
        last = self._tokens[-1] if self._tokens else Token(TokenType.EOF, "", 1, 1, 0)
        return Token(TokenType.EOF, "", last.line, last.column, last.offset)

    def peek(self, offset: int = 1) -> Token:
        """Peeks ahead in the token stream by offset steps."""
        idx = self._position + offset
        if idx < len(self._tokens):
            return self._tokens[idx]
        last = self._tokens[-1] if self._tokens else Token(TokenType.EOF, "", 1, 1, 0)
        return Token(TokenType.EOF, "", last.line, last.column, last.offset)

    def advance(self) -> Token:
        """Consumes and returns current token, advancing stream position."""
        token = self.current
        if self._position < len(self._tokens):
            self._position += 1
        return token

    def match(self, *types: TokenType) -> bool:
        """Checks if current token matches any of the specified types; advances if matched."""
        if self.current.type in types:
            self.advance()
            return True
        return False

    def check(self, type_: TokenType) -> bool:
        """Checks if current token matches type without advancing."""
        return self.current.type == type_

    def expect(self, type_: TokenType) -> Token:
        """Consumes current token if it matches expected type, or raises ValueError."""
        if self.check(type_):
            return self.advance()
        raise ValueError(f"Expected token type '{type_.name}', but found '{self.current.type.name}' ('{self.current.lexeme}') at L{self.current.line}:C{self.current.column}.")

    @property
    def is_at_end(self) -> bool:
        """Returns True if stream position is at EOF."""
        return self.current.type == TokenType.EOF
