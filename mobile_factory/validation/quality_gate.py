"""
Quality Gate System & Validation Gate Facade (v1.0.0)
Evaluates compilation status, architecture regression, semantic change diffs, and test planning to produce ValidationGateResults.
"""

from __future__ import annotations
from pathlib import Path
from typing import Dict, Any, List, Optional
from mobile_factory.generation.models import GeneratedFile
from mobile_factory.models.semantic_models import SemanticProjectModel
from mobile_factory.agents.semantic_connector import SemanticKnowledgeProvider
from mobile_factory.validation.models import (
    CompilationValidationResult, ArchitectureValidationResult, SemanticChangeReport,
    TestValidationResult, ReleaseReadinessReport, ValidationGateResult
)
from mobile_factory.validation.compilation import DartCompilationValidator
from mobile_factory.validation.architecture import ArchitectureRegressionValidator
from mobile_factory.validation.change_verification import ChangeVerificationEngine
from mobile_factory.validation.test_intelligence import TestValidationPlanner


class ReleaseReadinessEvaluator:
    """Evaluator determining overall release status (READY, WARNING, BLOCKED)."""

    def evaluate_readiness(
        self,
        compilation: CompilationValidationResult,
        architecture: ArchitectureValidationResult,
        semantic_diff: SemanticChangeReport
    ) -> ReleaseReadinessReport:
        """Computes ReleaseReadinessReport based on compilation errors, architecture status, and semantic diff."""
        blocking_errors: List[str] = []
        warnings: List[str] = []
        checks_passed = 0
        total_checks = 4

        # 1. Compilation check
        if compilation.status == "PASS":
            checks_passed += 1
        else:
            for err in compilation.errors:
                blocking_errors.append(f"Compilation error in '{err.file_path}': {err.message}")

        # 2. Architecture check
        if architecture.status == "PASS":
            checks_passed += 1
        else:
            for viol in architecture.violations:
                if viol.get("severity") == "ERROR":
                    blocking_errors.append(f"Architecture violation: {viol.get('message')}")
                else:
                    warnings.append(f"Architecture warning: {viol.get('message')}")

        # 3. Import warnings check
        if not compilation.warnings:
            checks_passed += 1
        else:
            for w in compilation.warnings:
                warnings.append(f"Import warning in '{w.file_path}': {w.message}")

        # 4. Semantic diff safety check
        if not semantic_diff.removed_classes:
            checks_passed += 1
        else:
            warnings.append(f"Transformation removed {len(semantic_diff.removed_classes)} classes.")

        # Determine release status
        if blocking_errors:
            release_status = "BLOCKED"
            confidence = max(0.0, 0.40 - (len(blocking_errors) * 0.1))
        elif warnings:
            release_status = "WARNING"
            confidence = max(0.60, 0.90 - (len(warnings) * 0.05))
        else:
            release_status = "READY"
            confidence = 0.98

        return ReleaseReadinessReport(
            release_status=release_status,
            confidence=confidence,
            checks_passed=checks_passed,
            total_checks=total_checks,
            warnings=warnings,
            blocking_errors=blocking_errors
        )


class ValidationGate:
    """
    Facade: ValidationGate

    Responsibilities:
        Orchestrates all validation layers:
        1. DartCompilationValidator
        2. ArchitectureRegressionValidator
        3. ChangeVerificationEngine
        4. TestValidationPlanner
        5. ReleaseReadinessEvaluator
    """

    def __init__(
        self,
        compilation_validator: Optional[DartCompilationValidator] = None,
        arch_validator: Optional[ArchitectureRegressionValidator] = None,
        change_engine: Optional[ChangeVerificationEngine] = None,
        test_planner: Optional[TestValidationPlanner] = None,
        readiness_evaluator: Optional[ReleaseReadinessEvaluator] = None
    ) -> None:
        self.compilation_validator = compilation_validator or DartCompilationValidator()
        self.arch_validator = arch_validator or ArchitectureRegressionValidator()
        self.change_engine = change_engine or ChangeVerificationEngine()
        self.test_planner = test_planner or TestValidationPlanner()
        self.readiness_evaluator = readiness_evaluator or ReleaseReadinessEvaluator()

    def evaluate_gate(
        self,
        generated_files: List[GeneratedFile],
        before_model: SemanticProjectModel,
        after_model: SemanticProjectModel,
        workspace_root: Optional[Path] = None
    ) -> ValidationGateResult:
        """
        Executes a complete Quality Gate validation across generated files and semantic models.

        Returns:
            ValidationGateResult detailing compilation status, architecture regression, semantic diff, and release readiness.
        """
        # 1. Compilation validation
        compilation_result = self.compilation_validator.validate_generated_files(generated_files)

        # 2. Architecture regression validation
        provider = SemanticKnowledgeProvider(after_model)
        arch_result = self.arch_validator.validate_architecture(provider)

        # 3. Semantic change verification
        semantic_diff = self.change_engine.verify_changes(before_model, after_model)

        # 4. Test validation planning
        test_result = self.test_planner.plan_test_validation(workspace_root)

        # 5. Release readiness evaluation
        readiness = self.readiness_evaluator.evaluate_readiness(
            compilation_result,
            arch_result,
            semantic_diff
        )

        gate_passed = readiness.release_status != "BLOCKED"

        return ValidationGateResult(
            gate_passed=gate_passed,
            readiness_report=readiness,
            compilation_result=compilation_result,
            architecture_result=arch_result,
            semantic_change_report=semantic_diff
        )
