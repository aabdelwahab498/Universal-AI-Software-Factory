"""
Dart 3.x Lexer Engine (v1.0.0)
Performs lexical analysis tokenizing Dart 3.x source text into a list of Tokens.
"""

from __future__ import annotations
from typing import List, Tuple
from mobile_factory.parsers.tokens import Token, TokenType
from mobile_factory.parsers.source_file import SourceFile


class Lexer:
    """Lexical analyzer scanning Dart source code character streams."""

    KEYWORDS = {
        "class": TokenType.KEYWORD_CLASS,
        "abstract": TokenType.KEYWORD_ABSTRACT,
        "sealed": TokenType.KEYWORD_SEALED,
        "final": TokenType.KEYWORD_FINAL,
        "base": TokenType.KEYWORD_BASE,
        "interface": TokenType.KEYWORD_INTERFACE,
        "mixin": TokenType.KEYWORD_MIXIN,
        "extension": TokenType.KEYWORD_EXTENSION,
        "type": TokenType.KEYWORD_TYPE,
        "enum": TokenType.KEYWORD_ENUM,
        "typedef": TokenType.KEYWORD_TYPEDEF,
        "import": TokenType.KEYWORD_IMPORT,
        "export": TokenType.KEYWORD_EXPORT,
        "library": TokenType.KEYWORD_LIBRARY,
        "part": TokenType.KEYWORD_PART,
        "of": TokenType.KEYWORD_OF,
        "as": TokenType.KEYWORD_AS,
        "show": TokenType.KEYWORD_SHOW,
        "hide": TokenType.KEYWORD_HIDE,
        "extends": TokenType.KEYWORD_EXTENDS,
        "implements": TokenType.KEYWORD_IMPLEMENTS,
        "with": TokenType.KEYWORD_WITH,
        "on": TokenType.KEYWORD_ON,
        "factory": TokenType.KEYWORD_FACTORY,
        "const": TokenType.KEYWORD_CONST,
        "var": TokenType.KEYWORD_VAR,
        "late": TokenType.KEYWORD_LATE,
        "required": TokenType.KEYWORD_REQUIRED,
        "static": TokenType.KEYWORD_STATIC,
        "get": TokenType.KEYWORD_GET,
        "set": TokenType.KEYWORD_SET,
        "async": TokenType.KEYWORD_ASYNC,
        "await": TokenType.KEYWORD_AWAIT,
        "yield": TokenType.KEYWORD_YIELD,
        "if": TokenType.KEYWORD_IF,
        "else": TokenType.KEYWORD_ELSE,
        "switch": TokenType.KEYWORD_SWITCH,
        "case": TokenType.KEYWORD_CASE,
        "default": TokenType.KEYWORD_DEFAULT,
        "return": TokenType.KEYWORD_RETURN,
        "void": TokenType.KEYWORD_VOID,
        "true": TokenType.KEYWORD_TRUE,
        "false": TokenType.KEYWORD_FALSE,
        "null": TokenType.KEYWORD_NULL,
    }

    def __init__(self, source_file: SourceFile) -> None:
        self.source_file = source_file
        self.content = source_file.content
        self._length = len(self.content)
        self._pos = 0
        self._line = 1
        self._column = 1

    def tokenize(self) -> List[Token]:
        """Scans entire source text and emits a list of Token objects ending with EOF."""
        tokens: List[Token] = []

        while self._pos < self._length:
            char = self.content[self._pos]

            # Whitespace
            if char in " \t\r":
                self._advance()
                continue
            if char == "\n":
                self._line += 1
                self._column = 1
                self._pos += 1
                continue

            # Single-line comment & Multi-line comment
            if char == "/" and self._peek() == "/":
                self._skip_single_line_comment()
                continue
            if char == "/" and self._peek() == "*":
                self._skip_multi_line_comment()
                continue

            # Annotations (@override, @freezed)
            if char == "@":
                start_line, start_col, start_pos = self._line, self._column, self._pos
                self._advance()
                annot_name = self._scan_identifier_name()
                tokens.append(Token(TokenType.ANNOTATION, f"@{annot_name}", start_line, start_col, start_pos))
                continue

            # String literals ('string' or "string")
            if char in "'\"":
                start_line, start_col, start_pos = self._line, self._column, self._pos
                str_val = self._scan_string(char)
                tokens.append(Token(TokenType.LITERAL_STRING, str_val, start_line, start_col, start_pos))
                continue

            # Numbers
            if char.isdigit():
                start_line, start_col, start_pos = self._line, self._column, self._pos
                num_val, is_double = self._scan_number()
                t_type = TokenType.LITERAL_DOUBLE if is_double else TokenType.LITERAL_INT
                tokens.append(Token(t_type, num_val, start_line, start_col, start_pos))
                continue

            # Identifiers and Keywords (support $ in Dart identifiers)
            if char.isalpha() or char in ["_", "$"]:
                start_line, start_col, start_pos = self._line, self._column, self._pos
                ident = self._scan_identifier_name()
                t_type = self.KEYWORDS.get(ident, TokenType.IDENTIFIER)
                tokens.append(Token(t_type, ident, start_line, start_col, start_pos))
                continue

            # Punctuation & Operators
            start_line, start_col, start_pos = self._line, self._column, self._pos
            if char == "(":
                self._advance()
                tokens.append(Token(TokenType.LPAREN, "(", start_line, start_col, start_pos))
            elif char == ")":
                self._advance()
                tokens.append(Token(TokenType.RPAREN, ")", start_line, start_col, start_pos))
            elif char == "{":
                self._advance()
                tokens.append(Token(TokenType.LBRACE, "{", start_line, start_col, start_pos))
            elif char == "}":
                self._advance()
                tokens.append(Token(TokenType.RBRACE, "}", start_line, start_col, start_pos))
            elif char == "[":
                self._advance()
                tokens.append(Token(TokenType.LBRACKET, "[", start_line, start_col, start_pos))
            elif char == "]":
                self._advance()
                tokens.append(Token(TokenType.RBRACKET, "]", start_line, start_col, start_pos))
            elif char == ";":
                self._advance()
                tokens.append(Token(TokenType.SEMICOLON, ";", start_line, start_col, start_pos))
            elif char == ",":
                self._advance()
                tokens.append(Token(TokenType.COMMA, ",", start_line, start_col, start_pos))
            elif char == ".":
                self._advance()
                tokens.append(Token(TokenType.DOT, ".", start_line, start_col, start_pos))
            elif char == ":":
                self._advance()
                tokens.append(Token(TokenType.COLON, ":", start_line, start_col, start_pos))
            elif char == "?":
                self._advance()
                tokens.append(Token(TokenType.QUESTION, "?", start_line, start_col, start_pos))
            elif char == "!":
                if self._peek() == "=":
                    self._advance()
                    self._advance()
                    tokens.append(Token(TokenType.NEQ, "!=", start_line, start_col, start_pos))
                else:
                    self._advance()
                    tokens.append(Token(TokenType.BANG, "!", start_line, start_col, start_pos))
            elif char == "=":
                if self._peek() == ">":
                    self._advance()
                    self._advance()
                    tokens.append(Token(TokenType.ARROW, "=>", start_line, start_col, start_pos))
                elif self._peek() == "=":
                    self._advance()
                    self._advance()
                    tokens.append(Token(TokenType.EQ, "==", start_line, start_col, start_pos))
                else:
                    self._advance()
                    tokens.append(Token(TokenType.ASSIGN, "=", start_line, start_col, start_pos))
            elif char == "<":
                if self._peek() == "=":
                    self._advance()
                    self._advance()
                    tokens.append(Token(TokenType.LTE, "<=", start_line, start_col, start_pos))
                else:
                    self._advance()
                    tokens.append(Token(TokenType.LT, "<", start_line, start_col, start_pos))
            elif char == ">":
                if self._peek() == "=":
                    self._advance()
                    self._advance()
                    tokens.append(Token(TokenType.GTE, ">=", start_line, start_col, start_pos))
                else:
                    self._advance()
                    tokens.append(Token(TokenType.GT, ">", start_line, start_col, start_pos))
            elif char == "+":
                self._advance()
                tokens.append(Token(TokenType.PLUS, "+", start_line, start_col, start_pos))
            elif char == "-":
                self._advance()
                tokens.append(Token(TokenType.MINUS, "-", start_line, start_col, start_pos))
            elif char == "*":
                self._advance()
                tokens.append(Token(TokenType.STAR, "*", start_line, start_col, start_pos))
            elif char == "/":
                self._advance()
                tokens.append(Token(TokenType.SLASH, "/", start_line, start_col, start_pos))
            else:
                self._advance()

        tokens.append(Token(TokenType.EOF, "", self._line, self._column, self._pos))
        return tokens

    def _advance(self) -> None:
        self._pos += 1
        self._column += 1

    def _peek(self, offset: int = 1) -> str:
        idx = self._pos + offset
        return self.content[idx] if idx < self._length else ""

    def _skip_single_line_comment(self) -> None:
        while self._pos < self._length and self.content[self._pos] != "\n":
            self._advance()

    def _skip_multi_line_comment(self) -> None:
        self._advance()  # /
        self._advance()  # *
        while self._pos < self._length - 1:
            if self.content[self._pos] == "*" and self.content[self._pos + 1] == "/":
                self._advance()
                self._advance()
                return
            if self.content[self._pos] == "\n":
                self._line += 1
                self._column = 1
                self._pos += 1
            else:
                self._advance()

    def _scan_identifier_name(self) -> str:
        start = self._pos
        while self._pos < self._length and (self.content[self._pos].isalnum() or self.content[self._pos] in ["_", "$"]):
            self._advance()
        return self.content[start:self._pos]

    def _scan_string(self, quote_char: str) -> str:
        self._advance()  # opening quote
        start = self._pos
        while self._pos < self._length and self.content[self._pos] != quote_char:
            if self.content[self._pos] == "\\" and self._pos + 1 < self._length:
                self._advance()
            self._advance()
        val = self.content[start:self._pos]
        if self._pos < self._length and self.content[self._pos] == quote_char:
            self._advance()  # closing quote
        return val

    def _scan_number(self) -> Tuple[str, bool]:
        start = self._pos
        is_double = False
        while self._pos < self._length and (self.content[self._pos].isdigit() or self.content[self._pos] == "."):
            if self.content[self._pos] == ".":
                if is_double or not self._peek().isdigit():
                    break
                is_double = True
            self._advance()
        return self.content[start:self._pos], is_double
