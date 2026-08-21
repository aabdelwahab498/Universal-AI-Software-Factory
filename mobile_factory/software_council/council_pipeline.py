"""
Software Council Pipeline (v1.0.0)
End-to-End Orchestrator executing:
PROJECT REQUIREMENTS -> ARCHITECTURE ENGINE -> ENGINEERING COUNCIL -> DECISION ENGINE -> CODE GENERATION -> VERIFICATION ENGINE -> CERTIFICATION
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.architecture_engine import ArchitecturePipelineAdapter, RequirementSpec, MasterArchitectureReport
from mobile_factory.code_generation import CodeGenerationPipelineAdapter
from mobile_factory.verification_engine import VerificationPipelineAdapter, VerificationReport
from mobile_factory.software_council.models import CouncilReport, ReviewReport
from mobile_factory.software_council.decision_engine import CouncilDecisionEngine
from mobile_factory.software_council.review_engine import AutonomousEngineeringReviewEngine
from mobile_factory.software_council.knowledge_memory import EngineeringKnowledgeMemory
from mobile_factory.software_council.report_builder import CouncilReportBuilder


class SoftwareCouncilPipeline:
    """
    Master multi-agent software engineering council pipeline orchestrator.
    """

    def __init__(
        self,
        arch_adapter: Optional[ArchitecturePipelineAdapter] = None,
        council_decision_engine: Optional[CouncilDecisionEngine] = None,
        review_engine: Optional[AutonomousEngineeringReviewEngine] = None,
        memory: Optional[EngineeringKnowledgeMemory] = None,
        code_gen_adapter: Optional[CodeGenerationPipelineAdapter] = None,
        verification_adapter: Optional[VerificationPipelineAdapter] = None,
        report_builder: Optional[CouncilReportBuilder] = None
    ) -> None:
        self.arch_adapter = arch_adapter or ArchitecturePipelineAdapter()
        self.council_decision_engine = council_decision_engine or CouncilDecisionEngine()
        self.review_engine = review_engine or AutonomousEngineeringReviewEngine()
        self.memory = memory or EngineeringKnowledgeMemory()
        self.code_gen_adapter = code_gen_adapter or CodeGenerationPipelineAdapter()
        self.verification_adapter = verification_adapter or VerificationPipelineAdapter()
        self.report_builder = report_builder or CouncilReportBuilder()

    def execute_council_pipeline(self, spec: RequirementSpec) -> Dict[str, Any]:
        """
        Executes end-to-end factory pipeline:
        Requirements -> Architect Engine -> Council Debate -> Decision -> Code Gen -> Verification -> Certification.

        Returns:
            Dict containing council_report, review_report, verification_report, markdown_report, and certified boolean.
        """
        # 1. Architecture Engine
        arch_report: MasterArchitectureReport = self.arch_adapter.design_system_architecture(spec)

        # 2. Engineering Council Debate & Decision Engine
        proposal = {
            "system_name": spec.system_name,
            "domain_type": spec.domain_type,
            "description": spec.description,
            "security_level": spec.security_level,
            "target_scale": spec.target_scale,
            "arch_report": arch_report
        }
        council_report: CouncilReport = self.council_decision_engine.evaluate_and_decide(spec.system_name, proposal)

        # 3. Autonomous Engineering Review Engine
        review_report: ReviewReport = self.review_engine.review_project(spec.system_name, council_report)

        # Check for Security Block
        if council_report.architecture_alignment == "NON_COMPLIANT_BLOCKED" or not review_report.passed:
            md_report = self.report_builder.build_markdown_report(council_report, review_report)
            return {
                "system_name": spec.system_name,
                "status": "BLOCKED",
                "certified": False,
                "council_report": council_report,
                "review_report": review_report,
                "verification_report": None,
                "markdown_report": md_report
            }

        # Store decision in knowledge memory
        for dec in council_report.decisions:
            self.memory.store_decision(dec)

        # 4. Code Generation Engine
        code_spec = self.arch_adapter.to_code_generation_spec(arch_report)
        gen_report = self.code_gen_adapter.generate_code_for_spec(code_spec)

        # 5. Verification Engine & Certification
        ver_report: VerificationReport = self.verification_adapter.verify_code_generation_report(gen_report)

        md_report = self.report_builder.build_markdown_report(council_report, review_report, ver_report)
        certified = ver_report.summary.certified and ver_report.status == "SUCCESS"

        return {
            "system_name": spec.system_name,
            "status": ver_report.status,
            "certified": certified,
            "arch_report": arch_report,
            "council_report": council_report,
            "review_report": review_report,
            "verification_report": ver_report,
            "markdown_report": md_report
        }
