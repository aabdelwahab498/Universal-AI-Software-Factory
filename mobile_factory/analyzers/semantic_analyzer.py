"""
DartSemanticAnalyzer Facade (v1.0.0)
Orchestrates topological project discovery, AST parsing, and semantic graph extraction to emit complete SemanticProjectModel objects.
"""

from __future__ import annotations
from pathlib import Path
from typing import Dict, Any, Optional
from mobile_factory.core.context import ExecutionContext
from mobile_factory.core.exceptions import MobileProjectAnalysisError
from mobile_factory.parsers.parser_service import DartParserService
from mobile_factory.analyzers.semantic_model_builder import SemanticModelBuilder
from mobile_factory.models.semantic_models import SemanticProjectModel


class DartSemanticAnalyzer:
    """
    Facade: DartSemanticAnalyzer

    Purpose:
        Executes semantic analysis across all Dart source code files in a target directory
        to build a unified SemanticProjectModel and architectural layer graph.
    """

    def __init__(
        self,
        parser_service: Optional[DartParserService] = None,
        model_builder: Optional[SemanticModelBuilder] = None
    ) -> None:
        self.parser_service = parser_service or DartParserService()
        self.model_builder = model_builder or SemanticModelBuilder()

    def analyze_semantic_project(
        self,
        project_path: Path,
        context: ExecutionContext
    ) -> SemanticProjectModel:
        """
        Parses all `.dart` files under project_path and constructs a SemanticProjectModel.

        Args:
            project_path: Path to root project directory.
            context: Active ExecutionContext tracking session state.

        Returns:
            SemanticProjectModel summarizing semantic code understanding.
        """
        if not project_path.exists():
            raise MobileProjectAnalysisError(f"Target project path '{project_path}' does not exist.")

        context.add_diagnostic(f"Beginning semantic analysis of project at '{project_path}'...")

        file_units: Dict[str, Dict[str, Any]] = {}

        # 1. Recurse over lib/ and test/ folders parsing .dart files
        for path in project_path.rglob("*.dart"):
            # Skip hidden and build folders
            parts = list(path.parts)
            if any(p.startswith(".") or p in ["build", ".dart_tool"] for p in parts):
                continue

            try:
                rel_path = str(path.relative_to(project_path))
                source_code = path.read_text(encoding="utf-8")
                unit_dict = self.parser_service.parse_source(source_code, context)
                file_units[rel_path] = unit_dict
            except Exception as e:
                context.add_diagnostic(f"Failed to parse '{path}': {e}")

        project_name = project_path.name
        model = self.model_builder.build_project_model(project_name, file_units)

        context.record_stage("SEMANTIC_ANALYSIS", "COMPLETED")
        context.add_diagnostic(f"Semantic analysis completed for '{project_name}' (Classes: {len(model.classes)}, Signals: {model.detected_framework_signals}).")

        return model
