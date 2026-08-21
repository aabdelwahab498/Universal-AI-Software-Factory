"""
Generation Pipeline Adapter (v1.0.0)
Integrates cross-platform application generation engines into Mobile Factory Orchestration workflows.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.generation_engine.application_spec import ApplicationSpecification, ApplicationSpecValidator
from mobile_factory.generation_engine.generation_strategy import GenerationStrategyEngine
from mobile_factory.generation_engine.blueprint_builder import ApplicationBlueprintBuilder
from mobile_factory.generation_engine.project_generator import MasterProjectGenerator
from mobile_factory.generation_engine.validation_adapter import GenerationValidationAdapter
from mobile_factory.generation_engine.report_builder import GenerationReportBuilder
from mobile_factory.generation_engine.models import GenerationReport


class GenerationPipelineAdapter:
    """
    Adapter component integrating full-stack application generation into factory pipeline.

    Lifecycle:
        APPLICATION SPECIFICATION
        ↓
        SPECIFICATION VALIDATION
        ↓
        GENERATION STRATEGY
        ↓
        BLUEPRINT CREATION
        ↓
        PROJECT GENERATION
        ↓
        DEPENDENCY RESOLUTION
        ↓
        VALIDATION GATE
        ↓
        GENERATION REPORT
    """

    def __init__(
        self,
        spec_validator: Optional[ApplicationSpecValidator] = None,
        strategy_engine: Optional[GenerationStrategyEngine] = None,
        blueprint_builder: Optional[ApplicationBlueprintBuilder] = None,
        project_generator: Optional[MasterProjectGenerator] = None,
        validation_adapter: Optional[GenerationValidationAdapter] = None,
        report_builder: Optional[GenerationReportBuilder] = None
    ) -> None:
        self.spec_validator = spec_validator or ApplicationSpecValidator()
        self.strategy_engine = strategy_engine or GenerationStrategyEngine()
        self.blueprint_builder = blueprint_builder or ApplicationBlueprintBuilder()
        self.project_generator = project_generator or MasterProjectGenerator()
        self.validation_adapter = validation_adapter or GenerationValidationAdapter()
        self.report_builder = report_builder or GenerationReportBuilder()

    def generate_application(self, spec: ApplicationSpecification) -> GenerationReport:
        """
        Executes end-to-end cross-platform application generation.

        Returns:
            GenerationReport master report.
        """
        # 1. Validate spec
        val_eval = self.spec_validator.validate_spec(spec)
        if not val_eval["valid"]:
            return self.report_builder.build_report(
                application_name=spec.application_name or "UNKNOWN",
                projects=[],
                validation_status="BLOCKED",
                status="BLOCKED"
            )

        # 2. Determine generation strategy
        strategy = self.strategy_engine.determine_strategy(spec)

        # 3. Build blueprint
        blueprint = self.blueprint_builder.build_blueprint(spec, strategy)

        # 4. Generate projects
        projects = self.project_generator.generate_projects(spec, strategy)

        # 5. Validate projects
        proj_val = self.validation_adapter.validate_projects(projects)

        # 6. Build report
        status = "SUCCESS" if proj_val["status"] in ["PASSED", "WARNING"] else "FAILED"
        return self.report_builder.build_report(
            application_name=spec.application_name,
            projects=projects,
            validation_status=proj_val["status"],
            status=status
        )
