"""
Symbol Model & Scope Infrastructure (v1.0.0)
Defines symbols, hierarchical scope trees, namespaces, type references, and import resolvers for Dart codebases.
"""

from __future__ import annotations
import threading
from enum import Enum, auto
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional
from mobile_factory.parsers.ast_nodes import ASTNode, InterfaceType


class SymbolKind(Enum):
    """Categories of declared code symbols."""
    CLASS = auto()
    SEALED_CLASS = auto()
    ABSTRACT_CLASS = auto()
    MIXIN = auto()
    EXTENSION = auto()
    ENUM = auto()
    TYPEDEF = auto()
    FUNCTION = auto()
    METHOD = auto()
    FIELD = auto()
    PARAMETER = auto()
    VARIABLE = auto()


@dataclass
class TypeReference:
    """Represents a reference to a resolved or unresolved type."""

    name: str
    is_nullable: bool = False
    generic_arguments: List[TypeReference] = field(default_factory=list)
    resolved_symbol: Optional[Symbol] = None

    def __str__(self) -> str:
        gen = f"<{', '.join(str(g) for g in self.generic_arguments)}>" if self.generic_arguments else ""
        nullability = "?" if self.is_nullable else ""
        return f"{self.name}{gen}{nullability}"


@dataclass
class Reference:
    """Represents an identifier reference in source code."""

    identifier: str
    scope_name: str
    target_symbol: Optional[Symbol] = None


@dataclass
class Symbol:
    """Represents a declared language symbol in the Dart codebase."""

    name: str
    kind: SymbolKind
    type_ref: Optional[TypeReference] = None
    ast_node: Optional[ASTNode] = None
    is_public: bool = True
    annotations: List[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        self.is_public = not self.name.startswith("_")


class Scope:
    """Hierarchical scope node tracking symbols declared in a specific lexical block."""

    def __init__(self, name: str, parent: Optional[Scope] = None) -> None:
        self.name = name
        self.parent = parent
        self.symbols: Dict[str, Symbol] = {}

    def define(self, symbol: Symbol) -> None:
        """Defines a symbol in the current scope."""
        self.symbols[symbol.name] = symbol

    def lookup(self, name: str) -> Optional[Symbol]:
        """Resolves a symbol by name in current or enclosing parent scopes."""
        if name in self.symbols:
            return self.symbols[name]
        if self.parent:
            return self.parent.lookup(name)
        return None


class SymbolTable:
    """Thread-safe symbol table managing scope trees and global package symbols."""

    def __init__(self) -> None:
        self._lock = threading.RLock()
        self.global_scope = Scope("global")

    def create_scope(self, name: str, parent: Optional[Scope] = None) -> Scope:
        """Instantiates a new scope under a parent scope (defaults to global)."""
        with self._lock:
            p = parent or self.global_scope
            return Scope(name, p)

    def define_global(self, symbol: Symbol) -> None:
        """Defines a top-level symbol in the global scope."""
        with self._lock:
            self.global_scope.define(symbol)

    def lookup_global(self, name: str) -> Optional[Symbol]:
        """Looks up a symbol in the global scope."""
        with self._lock:
            return self.global_scope.lookup(name)


class Namespace:
    """Represents a package or library module namespace containing public symbols."""

    def __init__(self, name: str) -> None:
        self.name = name
        self.exports: Dict[str, Symbol] = {}

    def add_export(self, symbol: Symbol) -> None:
        """Exposes a public symbol in the library namespace."""
        if symbol.is_public:
            self.exports[symbol.name] = symbol


class ImportResolver:
    """Resolves import URIs and prefix aliases to library namespaces."""

    def __init__(self) -> None:
        self._namespaces: Dict[str, Namespace] = {}

    def register_namespace(self, uri: str, namespace: Namespace) -> None:
        """Registers a package library namespace by URI."""
        self._namespaces[uri] = namespace

    def resolve_import(self, uri: str) -> Optional[Namespace]:
        """Retrieves registered namespace by import URI."""
        return self._namespaces.get(uri)
