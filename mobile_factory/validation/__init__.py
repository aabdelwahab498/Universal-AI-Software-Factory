"""
Mobile Factory Code Validation & Quality Verification Suite Package (v1.0.0)
Exposes ValidationGate, DartCompilationValidator, ArchitectureRegressionValidator,
ChangeVerificationEngine, TestValidationPlanner, ReleaseReadinessEvaluator, and validation models.
"""

from __future__ import annotations

from mobile_factory.validation.models import (
    ValidationError,
    ValidationWarning,
    CompilationValidationResult,
    ArchitectureValidationResult,
    SemanticChangeReport,
    TestValidationResult,
    ReleaseReadinessReport,
    ValidationGateResult,
)
from mobile_factory.validation.compilation import (
    SyntaxValidator,
    ImportValidationEngine,
    TypeReferenceValidator,
    DartCompilationValidator,
)
from mobile_factory.validation.architecture import (
    LayerViolationDetector,
    DependencyBoundaryValidator,
    ArchitectureRegressionValidator,
)
from mobile_factory.validation.change_verification import (
    BeforeAfterComparator,
    SemanticDiffAnalyzer,
    ChangeVerificationEngine,
)
from mobile_factory.validation.test_intelligence import (
    FlutterTestAnalyzer,
    TestValidationPlanner,
)
from mobile_factory.validation.quality_gate import (
    ReleaseReadinessEvaluator,
    ValidationGate,
)

__all__ = [
    "ValidationError",
    "ValidationWarning",
    "CompilationValidationResult",
    "ArchitectureValidationResult",
    "SemanticChangeReport",
    "TestValidationResult",
    "ReleaseReadinessReport",
    "ValidationGateResult",
    "SyntaxValidator",
    "ImportValidationEngine",
    "TypeReferenceValidator",
    "DartCompilationValidator",
    "LayerViolationDetector",
    "DependencyBoundaryValidator",
    "ArchitectureRegressionValidator",
    "BeforeAfterComparator",
    "SemanticDiffAnalyzer",
    "ChangeVerificationEngine",
    "FlutterTestAnalyzer",
    "TestValidationPlanner",
    "ReleaseReadinessEvaluator",
    "ValidationGate",
]
