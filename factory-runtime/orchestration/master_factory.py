"""
Master Application Factory Integration Layer (v1.0.0)
Serves as the canonical public entrypoint for full-stack application generation.
Delegates to FullStackOrchestrator while enforcing project spec validation,
transaction safety, secret audit, and atomic artifact commit.
"""

from __future__ import annotations
import json
import os
from typing import Dict, Any, Optional

from models.project_spec import FullStackProjectSpecification
from .full_stack_orchestrator import FullStackOrchestrator
from .execution_plan import ExecutionPlan
from .execution_result import ExecutionResult
from .errors import ValidationError


class MasterApplicationFactory:
    """
    Canonical Master Application Factory for Universal AI Software Factory.
    Sits at the top of the generation hierarchy and delegates execution
    directly to FullStackOrchestrator and individual factories.
    """

    def __init__(self, orchestrator: Optional[FullStackOrchestrator] = None):
        self.orchestrator = orchestrator

    def generate_application(
        self,
        spec: FullStackProjectSpecification,
        output_dir: Optional[str] = None
    ) -> ExecutionResult:
        """
        Executes full-stack application generation end-to-end for a given project specification.

        Args:
            spec: The canonical FullStackProjectSpecification intent model.
            output_dir: Optional target directory for atomic disk commit.

        Returns:
            ExecutionResult containing execution plan, artifact manifest, and status.
        """
        if not isinstance(spec, FullStackProjectSpecification):
            raise ValidationError(
                f"Invalid project specification type: expected FullStackProjectSpecification, got '{type(spec).__name__}'."
            )

        orchestrator = self.orchestrator or FullStackOrchestrator(output_dir=output_dir)
        if output_dir and orchestrator.output_dir != output_dir:
            orchestrator.output_dir = output_dir

        return orchestrator.execute(spec)

    def generate_from_json(
        self,
        json_str: str,
        output_dir: Optional[str] = None
    ) -> ExecutionResult:
        """Parses project specification JSON string and executes full-stack generation."""
        try:
            data = json.loads(json_str)
            spec = FullStackProjectSpecification.from_dict(data)
        except Exception as e:
            raise ValidationError(f"Failed to parse project specification JSON: {e}") from e

        return self.generate_application(spec, output_dir=output_dir)

    def generate_from_file(
        self,
        spec_path: str,
        output_dir: Optional[str] = None
    ) -> ExecutionResult:
        """Reads project specification from disk file path and executes full-stack generation."""
        if not os.path.exists(spec_path):
            raise ValidationError(f"Project specification file not found at path: '{spec_path}'.")

        try:
            with open(spec_path, "r", encoding="utf-8") as f:
                content = f.read()
            data = json.loads(content)
            spec = FullStackProjectSpecification.from_dict(data)
        except Exception as e:
            raise ValidationError(f"Failed to load project specification from '{spec_path}': {e}") from e

        return self.generate_application(spec, output_dir=output_dir)

    def create_execution_plan(self, spec: FullStackProjectSpecification) -> ExecutionPlan:
        """Constructs a deterministic ExecutionPlan for a project specification without executing generation."""
        if not isinstance(spec, FullStackProjectSpecification):
            raise ValidationError("Expected FullStackProjectSpecification instance.")
        orchestrator = self.orchestrator or FullStackOrchestrator()
        return orchestrator.create_plan(spec)
