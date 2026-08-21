"""
IMobileValidator Abstract Contract (v1.0.0)
Defines the public interface for Quality Gate validation, static security auditing, and test coverage checks.
"""

from __future__ import annotations
from abc import ABC, abstractmethod
from pathlib import Path
from mobile_factory.models.validation_models import ValidationResult
from mobile_factory.core.context import ExecutionContext


class IMobileValidator(ABC):
    """
    Interface: IMobileValidator

    Purpose:
        Executes static analysis, OWASP Mobile security audits, architecture boundary checks,
        and test coverage validation against generated Flutter projects.

    Responsibilities:
        - Validate Dart static analysis rules (`flutter analyze`).
        - Perform OWASP Mobile security checks (hardcoded keys, unsecure storage, HTTP usage).
        - Verify zero-stub compliance (zero TODOs, zero unhandled stubs).
        - Measure unit and widget test coverage against the FDL threshold (≥ 85.0%).

    Expected Inputs:
        - project_path: Absolute Path to root of generated Flutter project.
        - context: Active ExecutionContext tracking session state.

    Expected Outputs:
        - ValidationResult containing pass/fail status, diagnostic items, and coverage scores.

    Dependencies:
        - mobile_factory.models.validation_models.ValidationResult
        - mobile_factory.core.context.ExecutionContext

    Extension Points:
        - Custom security compliance rules for HIPAA, PCI-DSS, or enterprise security frameworks.
    """

    @abstractmethod
    def validate_project(
        self,
        project_path: Path,
        context: ExecutionContext
    ) -> ValidationResult:
        """
        Executes Quality Gate validation checks against a target Flutter project directory.

        Args:
            project_path: Path to target Flutter project root.
            context: Session execution context.

        Returns:
            ValidationResult summarizing test coverage, security issues, and diagnostic items.
        """
        pass
