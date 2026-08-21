"""
IDartParser Abstract Contract (v1.0.0)
Defines the public interface for Dart source code AST parsing and symbol extraction.
"""

from __future__ import annotations
from abc import ABC, abstractmethod
from typing import Dict, Any, List
from mobile_factory.core.context import ExecutionContext


class IDartParser(ABC):
    """
    Interface: IDartParser

    Purpose:
        Parses Dart 3.x source code strings or files into Abstract Syntax Trees (AST)
        and extracts class, function, variable, import, and annotation symbols.

    Responsibilities:
        - Parse Dart source code syntax without syntax error crashes.
        - Extract declared class names, mixins, extensions, and enums.
        - Identify class fields, constructor signatures, and method annotations (`@freezed`, `@riverpod`).

    Expected Inputs:
        - source_code: Raw Dart 3.x source code string.
        - context: Active ExecutionContext tracking session state.

    Expected Outputs:
        - Dict[str, Any] AST symbol dictionary containing classes, methods, imports, and annotations.

    Dependencies:
        - mobile_factory.core.context.ExecutionContext

    Extension Points:
        - Alternative AST parser implementations using native `dart analyzer` CLI or regex fallbacks.
    """

    @abstractmethod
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
        pass

    @abstractmethod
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
        pass
