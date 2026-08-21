"""
Generation Report Builder (v1.0.0)
Synthesizes generated projects, file metrics, LOC, and validation results into master GenerationReports.
"""

from __future__ import annotations
from typing import Dict, Any, List
from mobile_factory.generation_engine.models import GenerationReport, GeneratedProject


class GenerationReportBuilder:
    """Report builder compiling cross-platform generation reports."""

    def build_report(
        self,
        application_name: str,
        projects: List[GeneratedProject],
        validation_status: str = "PASSED",
        status: str = "SUCCESS"
    ) -> GenerationReport:
        """
        Compiles a GenerationReport.

        Returns:
            GenerationReport master report.
        """
        total_files = sum(len(p.artifacts) for p in projects)
        total_loc = sum(sum(len(a.content.splitlines()) for a in p.artifacts) for p in projects)

        return GenerationReport(
            application_name=application_name,
            status=status,
            generated_projects=projects,
            total_files=total_files,
            total_loc=total_loc,
            validation_status=validation_status
        )
