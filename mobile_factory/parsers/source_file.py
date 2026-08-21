"""
SourceFile & SourceMap Component (v1.0.0)
Manages source code text, line offset mapping, and AST node position tracking.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Any, List, Tuple, Optional


@dataclass(frozen=True)
class SourceLocation:
    """Represents a position in a source file (line, column, character offset)."""

    line: int
    column: int
    offset: int

    def __str__(self) -> str:
        return f"L{self.line}:C{self.column}"


class SourceFile:
    """Represents raw source code text and calculates line/column offsets."""

    def __init__(self, content: str, path: Optional[Path] = None) -> None:
        self.content = content
        self.path = path
        self._line_offsets: List[int] = [0]
        for idx, char in enumerate(content):
            if char == "\n":
                self._line_offsets.append(idx + 1)

    def get_location(self, offset: int) -> SourceLocation:
        """Translates a character offset into a line and column SourceLocation."""
        if offset < 0:
            return SourceLocation(1, 1, 0)

        # Binary search for line number
        low = 0
        high = len(self._line_offsets) - 1
        line_idx = 0

        while low <= high:
            mid = (low + high) // 2
            if self._line_offsets[mid] <= offset:
                line_idx = mid
                low = mid + 1
            else:
                high = mid - 1

        line = line_idx + 1
        column = offset - self._line_offsets[line_idx] + 1
        return SourceLocation(line, column, offset)


class SourceMap:
    """Maps AST nodes to SourceLocation ranges in a SourceFile."""

    def __init__(self, source_file: SourceFile) -> None:
        self.source_file = source_file
        self._node_spans: Dict[int, Tuple[SourceLocation, SourceLocation]] = {}

    def register_span(self, node_id: int, start_offset: int, end_offset: int) -> None:
        """Registers start and end SourceLocations for an AST node by Python id(node)."""
        start_loc = self.source_file.get_location(start_offset)
        end_loc = self.source_file.get_location(end_offset)
        self._node_spans[node_id] = (start_loc, end_loc)

    def get_span(self, node_id: int) -> Optional[Tuple[SourceLocation, SourceLocation]]:
        """Retrieves start and end SourceLocations for an AST node."""
        return self._node_spans.get(node_id)
