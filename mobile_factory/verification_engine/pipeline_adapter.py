"""
Verification Pipeline Adapter (v1.0.0)
Integrates autonomous verification, testing, and self-repair with factory engines:
Generation Engine, Code Generation Engine, Migration Engine, and Self Healing Engine.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.code_generation.models import GeneratedProject, CodeGenerationReport
from mobile_factory.verification_engine.models import VerificationReport
from mobile_factory.verification_engine.verification_pipeline import VerificationPipeline


class VerificationPipelineAdapter:
    """
    Adapter component integrating autonomous verification into factory orchestration pipelines.
    """

    def __init__(self, pipeline: Optional[VerificationPipeline] = None) -> None:
        self.pipeline = pipeline or VerificationPipeline()

    def verify_code_generation_report(
        self,
        report: CodeGenerationReport,
        max_repair_attempts: int = 3
    ) -> VerificationReport:
        """
        Runs verification pipeline on a CodeGenerationReport from Sprint 6.3.

        Returns:
            VerificationReport master report.
        """
        return self.pipeline.execute_pipeline(
            application_name=report.application_name,
            projects=report.generated_projects,
            max_repair_attempts=max_repair_attempts
        )

    def verify_single_project(
        self,
        project: GeneratedProject,
        max_repair_attempts: int = 3
    ) -> VerificationReport:
        """
        Runs verification pipeline on a single GeneratedProject.

        Returns:
            VerificationReport master report.
        """
        return self.pipeline.execute_pipeline(
            application_name=project.project_name,
            projects=[project],
            max_repair_attempts=max_repair_attempts
        )
