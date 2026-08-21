"""
Autonomous Verification Intelligence Engine Package (v1.0.0)
Sprint 6.4 - Universal AI Software Factory
"""

from mobile_factory.verification_engine.models import (
    CompilationTarget,
    CompilationResult,
    CompilationError,
    BuildArtifact,
    UnitTestResult,
    IntegrationTestResult,
    RepairSuggestion,
    RepairAction,
    VerificationReport,
    VerificationSummary,
    VerificationMetrics,
)
from mobile_factory.verification_engine.compiler_engine import AutonomousCompilerEngine
from mobile_factory.verification_engine.unit_test_engine import AutonomousUnitTestEngine
from mobile_factory.verification_engine.integration_test_engine import AutonomousIntegrationTestEngine
from mobile_factory.verification_engine.static_analysis_engine import StaticCodeAnalysisEngine
from mobile_factory.verification_engine.repair_engine import AutonomousCodeRepairEngine
from mobile_factory.verification_engine.verification_pipeline import VerificationPipeline
from mobile_factory.verification_engine.report_builder import VerificationReportBuilder
from mobile_factory.verification_engine.pipeline_adapter import VerificationPipelineAdapter

__all__ = [
    "CompilationTarget",
    "CompilationResult",
    "CompilationError",
    "BuildArtifact",
    "UnitTestResult",
    "IntegrationTestResult",
    "RepairSuggestion",
    "RepairAction",
    "VerificationReport",
    "VerificationSummary",
    "VerificationMetrics",
    "AutonomousCompilerEngine",
    "AutonomousUnitTestEngine",
    "AutonomousIntegrationTestEngine",
    "StaticCodeAnalysisEngine",
    "AutonomousCodeRepairEngine",
    "VerificationPipeline",
    "VerificationReportBuilder",
    "VerificationPipelineAdapter",
]
