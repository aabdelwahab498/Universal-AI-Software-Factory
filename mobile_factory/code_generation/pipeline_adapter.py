"""
Code Generation Pipeline Adapter (v1.0.0)
Integrates autonomous code generation intelligence into Mobile Factory Orchestration workflows.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.code_generation.models import (
    CodeGenerationSpec, CodeGenerationReport, GeneratedProject, DomainEntity, DomainEntityField
)
from mobile_factory.code_generation.project_assembler import ProjectAssembler
from mobile_factory.code_generation.report_builder import CodeGenerationReportBuilder


class CodeGenerationPipelineAdapter:
    """
    Adapter component integrating production code generation into factory pipeline workflows.

    Execution Lifecycle:
        CodeGenerationSpec
        ↓
        Spec Validation
        ↓
        Project Assembler Execution
        ↓
        Multi-Platform Source Code Generation
        ↓
        Compilation & Syntax Validation Gate
        ↓
        Clean Architecture Quality Audit
        ↓
        Code Generation Report Compilation
    """

    def __init__(
        self,
        project_assembler: Optional[ProjectAssembler] = None,
        report_builder: Optional[CodeGenerationReportBuilder] = None
    ) -> None:
        self.project_assembler = project_assembler or ProjectAssembler()
        self.report_builder = report_builder or CodeGenerationReportBuilder()

    def generate_code_for_spec(
        self,
        spec: CodeGenerationSpec
    ) -> CodeGenerationReport:
        """
        Executes end-to-end autonomous production code generation.

        Args:
            spec: CodeGenerationSpec configuration object

        Returns:
            CodeGenerationReport master report.
        """
        # 1. Spec Validation
        if not spec.application_name or not spec.target_platforms:
            return self.report_builder.build_report(
                application_name=spec.application_name or "INVALID_SPEC",
                projects=[],
                status="BLOCKED",
                validation_gate_status="FAILED"
            )

        # Ensure default entity if none provided
        if not spec.entities:
            spec.entities = [
                DomainEntity(
                    entity_name="Account",
                    fields=[
                        DomainEntityField(field_name="AccountName", field_type="string", is_required=True),
                        DomainEntityField(field_name="Balance", field_type="double", is_required=True)
                    ]
                )
            ]

        # 2. Project Assembly
        projects = self.project_assembler.assemble_full_stack_projects(spec)

        # 3. Validation Gate & Quality Audit
        all_passed = all(
            p.compilation_result and p.compilation_result.is_successful
            for p in projects
        )

        status = "SUCCESS" if all_passed else "WARNING"
        gate_status = "PASSED" if all_passed else "FAILED"

        # 4. Report Compilation
        return self.report_builder.build_report(
            application_name=spec.application_name,
            projects=projects,
            status=status,
            validation_gate_status=gate_status
        )

    def generate_single_platform(
        self,
        application_name: str,
        platform: str,
        entities: Optional[List[DomainEntity]] = None
    ) -> CodeGenerationReport:
        """
        Generates production-ready code for a single platform (FLUTTER, REACT, ASPNET, FASTAPI).

        Returns:
            CodeGenerationReport master report.
        """
        spec = CodeGenerationSpec(
            application_name=application_name,
            target_platforms=[platform.upper()],
            entities=entities or [DomainEntity(entity_name="UserProfile")]
        )
        return self.generate_code_for_spec(spec)
