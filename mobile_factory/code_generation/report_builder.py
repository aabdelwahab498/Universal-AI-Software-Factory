"""
Code Generation Report Builder (v1.0.0)
Compiles master CodeGenerationReport dataclasses evaluating total files, lines of code,
compilation readiness score, architecture compliance score, and validation status.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.code_generation.models import GeneratedProject, CodeGenerationReport


class CodeGenerationReportBuilder:
    """
    Compiles detailed audit and completion reports for autonomous code generation workflows.
    """

    def build_report(
        self,
        application_name: str,
        projects: List[GeneratedProject],
        status: str = "SUCCESS",
        validation_gate_status: str = "PASSED"
    ) -> CodeGenerationReport:
        """
        Compiles and returns a CodeGenerationReport instance.

        Args:
            application_name: Name of application
            projects: List of generated projects
            status: SUCCESS, WARNING, or BLOCKED
            validation_gate_status: PASSED or FAILED

        Returns:
            CodeGenerationReport master report.
        """
        total_files = sum(len(p.files) for p in projects)
        total_loc = sum(p.total_lines for p in projects)

        compilation_scores = [
            100.0 if (p.compilation_result and p.compilation_result.is_successful) else 0.0
            for p in projects
        ]
        avg_compilation = (sum(compilation_scores) / len(compilation_scores)) if compilation_scores else 100.0

        arch_scores = [
            p.architecture_score.score if p.architecture_score else 100.0
            for p in projects
        ]
        avg_arch = (sum(arch_scores) / len(arch_scores)) if arch_scores else 100.0

        return CodeGenerationReport(
            application_name=application_name,
            status=status,
            total_files=total_files,
            total_lines_of_code=total_loc,
            compilation_readiness_score=avg_compilation,
            architecture_compliance_score=avg_arch,
            generated_projects=projects,
            validation_gate_status=validation_gate_status
        )
