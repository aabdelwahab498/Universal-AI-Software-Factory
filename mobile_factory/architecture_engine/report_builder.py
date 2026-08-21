"""
Master Architecture Report Builder (v1.0.0)
Compiles MasterArchitectureReport dataclasses combining all subsystem architecture outputs.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.architecture_engine.models import (
    RequirementAnalysisReport, DomainArchitectureModel, ArchitectureDecision,
    TechStackDecision, DatabaseArchitectureReport, APIArchitectureReport,
    EventArchitectureReport, SecurityReport, ObservabilityReport,
    DeploymentReport, ADRRecord, RoadmapReport, ArchitectureValidationResult,
    MasterArchitectureReport
)


class MasterReportBuilder:
    """
    Compiles master architecture blueprint reports.
    """

    def build_master_report(
        self,
        system_name: str,
        req_report: RequirementAnalysisReport,
        domain_model: DomainArchitectureModel,
        arch_decision: ArchitectureDecision,
        tech_stack: List[TechStackDecision],
        db_report: DatabaseArchitectureReport,
        api_report: APIArchitectureReport,
        event_report: EventArchitectureReport,
        security_report: SecurityReport,
        observability_report: ObservabilityReport,
        deployment_report: DeploymentReport,
        adrs: List[ADRRecord],
        roadmap: RoadmapReport,
        validation_result: ArchitectureValidationResult
    ) -> MasterArchitectureReport:
        """
        Compiles all subsystem outputs into a single MasterArchitectureReport.

        Returns:
            MasterArchitectureReport master report object.
        """
        score = validation_result.maintainability_score if validation_result.is_valid else 0.0

        return MasterArchitectureReport(
            system_name=system_name,
            requirement_analysis=req_report,
            domain_model=domain_model,
            architecture_decision=arch_decision,
            tech_stack=tech_stack,
            database_architecture=db_report,
            api_architecture=api_report,
            event_architecture=event_report,
            security_architecture=security_report,
            observability_architecture=observability_report,
            deployment_architecture=deployment_report,
            adrs=adrs,
            roadmap=roadmap,
            validation_result=validation_result,
            quality_score=score
        )
