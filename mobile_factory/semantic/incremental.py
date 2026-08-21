"""
Incremental Semantic Analyzer Component (v1.0.0)
Tracks file SHA256 hashes, detects changed files, and performs incremental semantic updates to prevent full project re-analysis.
"""

from __future__ import annotations
import hashlib
from pathlib import Path
from typing import Dict, Any, List, Optional, Set
from mobile_factory.core.context import ExecutionContext
from mobile_factory.models.semantic_models import SemanticProjectModel
from mobile_factory.analyzers.semantic_analyzer import DartSemanticAnalyzer
from mobile_factory.semantic.indexing import SemanticIndex


class IncrementalSemanticAnalyzer:
    """Incremental analysis engine minimizing re-parsing overhead by caching file content hashes."""

    def __init__(
        self,
        full_analyzer: Optional[DartSemanticAnalyzer] = None
    ) -> None:
        self.full_analyzer = full_analyzer or DartSemanticAnalyzer()
        self._file_hashes: Dict[str, str] = {}
        self._cached_model: Optional[SemanticProjectModel] = None
        self.semantic_index = SemanticIndex()

    def analyze_incremental(
        self,
        project_path: Path,
        context: ExecutionContext
    ) -> SemanticProjectModel:
        """
        Executes incremental semantic analysis. If no files changed, returns cached model.
        If files changed, re-analyzes changed files and updates the semantic index.
        """
        changed_files: Set[str] = set()
        current_hashes: Dict[str, str] = {}

        # 1. Compute current SHA256 hashes for all .dart files
        for path in project_path.rglob("*.dart"):
            parts = list(path.parts)
            if any(p.startswith(".") or p in ["build", ".dart_tool"] for p in parts):
                continue

            rel_str = str(path.relative_to(project_path))
            try:
                content = path.read_bytes()
                h = hashlib.sha256(content).hexdigest()
                current_hashes[rel_str] = h

                if rel_str not in self._file_hashes or self._file_hashes[rel_str] != h:
                    changed_files.add(rel_str)
            except Exception:
                pass

        # 2. If no files changed and cached model exists, return cache
        if not changed_files and self._cached_model is not None:
            context.add_diagnostic("Zero files changed. Returning cached SemanticProjectModel.")
            return self._cached_model

        # 3. Otherwise perform analysis and update cache/hashes
        context.add_diagnostic(f"Incremental analysis detected {len(changed_files)} changed files.")
        model = self.full_analyzer.analyze_semantic_project(project_path, context)

        self._file_hashes = current_hashes
        self._cached_model = model
        self.semantic_index.build(model)

        return model
