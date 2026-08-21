"""
Architecture Decision Engine (v1.0.0)
Master coordinator executing requirements analysis, DDD discovery, architecture selection,
tech selection, database/API/security/event/observability/deployment design, ADR generation,
roadmap creation, and quality validation.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.architecture_engine.models import (
    RequirementSpec, MasterArchitectureReport
)
from mobile_factory.architecture_engine.requirements_analyzer import RequirementsAnalyzer
from mobile_factory.architecture_engine.domain_discovery import DomainDiscoveryEngine
from mobile_factory.architecture_engine.architecture_selector import ArchitectureSelector
from mobile_factory.architecture_engine.technology_selector import TechnologySelector
from mobile_factory.architecture_engine.database_designer import DatabaseDesigner
from mobile_factory.architecture_engine.api_designer import APIDesigner
from mobile_factory.architecture_engine.security_architect import SecurityArchitect
from mobile_factory.architecture_engine.event_architect import EventArchitect
from mobile_factory.architecture_engine.observability_architect import ObservabilityArchitect
from mobile_factory.architecture_engine.deployment_architect import DeploymentArchitect
from mobile_factory.architecture_engine.adr_generator import ADRGenerator
from mobile_factory.architecture_engine.roadmap_builder import RoadmapBuilder
from mobile_factory.architecture_engine.quality_validator import QualityValidator
from mobile_factory.architecture_engine.report_builder import MasterReportBuilder


class ArchitectureDecisionEngine:
    """
    Master Architect Intelligence Engine coordinating all architectural design sub-systems.
    """

    def __init__(
        self,
        req_analyzer: Optional[RequirementsAnalyzer] = None,
        domain_discovery: Optional[DomainDiscoveryEngine] = None,
        arch_selector: Optional[ArchitectureSelector] = None,
        tech_selector: Optional[TechnologySelector] = None,
        db_designer: Optional[DatabaseDesigner] = None,
        api_designer: Optional[APIDesigner] = None,
        security_architect: Optional[SecurityArchitect] = None,
        event_architect: Optional[EventArchitect] = None,
        observability_architect: Optional[ObservabilityArchitect] = None,
        deployment_architect: Optional[DeploymentArchitect] = None,
        adr_generator: Optional[ADRGenerator] = None,
        roadmap_builder: Optional[RoadmapBuilder] = None,
        quality_validator: Optional[QualityValidator] = None,
        report_builder: Optional[MasterReportBuilder] = None
    ) -> None:
        self.req_analyzer = req_analyzer or RequirementsAnalyzer()
        self.domain_discovery = domain_discovery or DomainDiscoveryEngine()
        self.arch_selector = arch_selector or ArchitectureSelector()
        self.tech_selector = tech_selector or TechnologySelector()
        self.db_designer = db_designer or DatabaseDesigner()
        self.api_designer = api_designer or APIDesigner()
        self.security_architect = security_architect or SecurityArchitect()
        self.event_architect = event_architect or EventArchitect()
        self.observability_architect = observability_architect or ObservabilityArchitect()
        self.deployment_architect = deployment_architect or DeploymentArchitect()
        self.adr_generator = adr_generator or ADRGenerator()
        self.roadmap_builder = roadmap_builder or RoadmapBuilder()
        self.quality_validator = quality_validator or QualityValidator()
        self.report_builder = report_builder or MasterReportBuilder()

    def create_master_architecture(self, spec: RequirementSpec) -> MasterArchitectureReport:
        """
        Executes end-to-end architectural analysis and designs complete software architecture blueprint.

        Returns:
            MasterArchitectureReport object.
        """
        # 1. Requirements Analysis
        req_report = self.req_analyzer.analyze_requirements(spec)

        # 2. Domain Discovery (DDD)
        domain_model = self.domain_discovery.discover_domain_model(spec)

        # 3. Architecture & Tech Selection
        arch_decision = self.arch_selector.select_architecture(spec)
        tech_stack = self.tech_selector.select_technology_stack(spec)

        # 4. Detailed Design Subsystems
        db_report = self.db_designer.design_database(spec, domain_model)
        api_report = self.api_designer.design_api(spec, domain_model)
        security_report = self.security_architect.design_security(spec)
        event_report = self.event_architect.design_event_architecture(spec, domain_model)
        observability_report = self.observability_architect.design_observability(spec)
        deployment_report = self.deployment_architect.design_deployment(spec)

        # 5. ADRs & Roadmap
        adrs = self.adr_generator.generate_adrs(spec, arch_decision, tech_stack)
        roadmap = self.roadmap_builder.build_roadmap(spec, domain_model)

        # 6. Quality Validation Audit
        validation_result = self.quality_validator.validate_architecture(
            domain_model, arch_decision, tech_stack, db_report, api_report, security_report
        )

        # 7. Compile Master Report
        return self.report_builder.build_master_report(
            system_name=spec.system_name,
            req_report=req_report,
            domain_model=domain_model,
            arch_decision=arch_decision,
            tech_stack=tech_stack,
            db_report=db_report,
            api_report=api_report,
            event_report=event_report,
            security_report=security_report,
            observability_report=observability_report,
            deployment_report=deployment_report,
            adrs=adrs,
            roadmap=roadmap,
            validation_result=validation_result
        )
