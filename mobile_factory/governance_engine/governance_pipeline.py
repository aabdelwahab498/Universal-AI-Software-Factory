"""
Governance Pipeline (v1.0.0)
End-to-End Governance Pipeline executing:
PRODUCT INTELLIGENCE -> ARCHITECTURE ENGINE -> SOFTWARE COUNCIL -> CODE GENERATION ENGINE -> VERIFICATION ENGINE -> GOVERNANCE ENGINE -> CERTIFICATION
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.product_intelligence import ProductPipelineAdapter
from mobile_factory.governance_engine.models import GovernanceReport, GovernanceViolation
from mobile_factory.governance_engine.policy_registry import PolicyRegistry
from mobile_factory.governance_engine.compliance_engine import AutonomousComplianceEngine
from mobile_factory.governance_engine.architecture_governance import ArchitectureGovernanceEngine
from mobile_factory.governance_engine.security_governance import SecurityGovernanceEngine
from mobile_factory.governance_engine.engineering_standards import EngineeringStandardsEngine
from mobile_factory.governance_engine.audit_engine import AutonomousAuditEngine
from mobile_factory.governance_engine.risk_management import EnterpriseRiskEngine
from mobile_factory.governance_engine.report_builder import GovernanceReportBuilder


class GovernancePipeline:
    """
    Master Governance Pipeline Orchestrator.
    """

    def __init__(
        self,
        product_adapter: Optional[ProductPipelineAdapter] = None,
        policy_registry: Optional[PolicyRegistry] = None,
        compliance_engine: Optional[AutonomousComplianceEngine] = None,
        arch_governance: Optional[ArchitectureGovernanceEngine] = None,
        sec_governance: Optional[SecurityGovernanceEngine] = None,
        standards_engine: Optional[EngineeringStandardsEngine] = None,
        audit_engine: Optional[AutonomousAuditEngine] = None,
        risk_engine: Optional[EnterpriseRiskEngine] = None,
        report_builder: Optional[GovernanceReportBuilder] = None
    ) -> None:
        self.product_adapter = product_adapter or ProductPipelineAdapter()
        self.policy_registry = policy_registry or PolicyRegistry()
        self.compliance_engine = compliance_engine or AutonomousComplianceEngine(self.policy_registry)
        self.arch_governance = arch_governance or ArchitectureGovernanceEngine()
        self.sec_governance = sec_governance or SecurityGovernanceEngine()
        self.standards_engine = standards_engine or EngineeringStandardsEngine()
        self.audit_engine = audit_engine or AutonomousAuditEngine()
        self.risk_engine = risk_engine or EnterpriseRiskEngine()
        self.report_builder = report_builder or GovernanceReportBuilder()

    def execute_governance(
        self,
        idea_prompt: str,
        project_name: str = "EnterpriseApp",
        security_level: str = "HIGH",
        compliance_standard: str = "GDPR"
    ) -> Dict[str, Any]:
        """
        Executes end-to-end factory pipeline with enterprise governance audit and certification.

        Returns:
            Dict containing governance report, upstream factory results, and certified boolean.
        """
        # Record Audit Start
        self.audit_engine.record_audit_event(
            actor="GovernancePipeline",
            action="INITIATE_GOVERNANCE_AUDIT",
            reasoning=f"Starting governance evaluation for {project_name}.",
            evidence=f"Prompt: '{idea_prompt}' | Standard: {compliance_standard}"
        )

        # 1. Product Intelligence -> Architecture -> Council -> Code Gen -> Verification
        prod_res = self.product_adapter.process_idea(
            idea_prompt=idea_prompt,
            project_name=project_name,
            security_level=security_level
        )

        proposal = {
            "project_name": project_name,
            "idea_prompt": idea_prompt,
            "description": f"{idea_prompt}. {prod_res.get('prd_markdown', '')}",
            "security_level": security_level,
            "is_unsafe": security_level.upper() == "UNSAFE",
            "prod_res": prod_res
        }

        # 2. Compliance Engine Audit
        comp_report = self.compliance_engine.audit_compliance(project_name, proposal, compliance_standard)
        self.audit_engine.record_audit_event(
            actor="AutonomousComplianceEngine",
            action="AUDIT_REGULATORY_COMPLIANCE",
            reasoning=f"Audited project against {compliance_standard} framework.",
            evidence=f"Status: {comp_report.status} | Violations: {len(comp_report.violations)}"
        )

        # 3. Architecture Governance
        arch_res = self.arch_governance.validate_architecture(proposal)
        self.audit_engine.record_audit_event(
            actor="ArchitectureGovernanceEngine",
            action="AUDIT_ARCHITECTURE",
            reasoning="Audited Clean Architecture layer boundaries.",
            evidence=f"Score: {arch_res['score']} | Status: {arch_res['status']}"
        )

        # 4. Security Governance
        sec_res = self.sec_governance.audit_security(proposal)
        self.audit_engine.record_audit_event(
            actor="SecurityGovernanceEngine",
            action="AUDIT_SECURITY_POSTURE",
            reasoning="Audited OWASP Top 10 vulnerabilities and authentication guards.",
            evidence=f"Security Posture Score: {sec_res['security_posture_score']} | Status: {sec_res['status']}"
        )

        # 5. Engineering Standards
        std_res = self.standards_engine.validate_standards(proposal)

        # Aggregate All Violations
        all_violations: List[GovernanceViolation] = []
        all_violations.extend(comp_report.violations)
        all_violations.extend(arch_res["violations"])
        all_violations.extend(sec_res["violations"])
        all_violations.extend(std_res["violations"])

        # Upstream blocked status
        upstream_blocked = not prod_res.get("certified", True) or prod_res.get("status") == "BLOCKED"
        if upstream_blocked:
            all_violations.append(GovernanceViolation(
                violation_id="VIOL-UPSTREAM-001",
                policy_name="Upstream Factory Block",
                category="SECURITY",
                severity="CRITICAL",
                message="Upstream factory engines or council blocked generation due to security/quality failure."
            ))

        # 6. Risk Assessment Matrix
        risk_matrix = self.risk_engine.evaluate_risk(all_violations, proposal)

        # Determine Overall Status
        has_critical = any(v.severity in ["CRITICAL", "HIGH"] for v in all_violations)
        overall_status = "BLOCKED" if has_critical or upstream_blocked else "PASS"

        comp_score = 100.0 if comp_report.status == "PASS" else 50.0
        sec_score = sec_res["security_posture_score"]
        arch_score = arch_res["score"]

        recommendations = [
            "Maintain automated security scanning in CI/CD pipeline",
            "Ensure encrypted secrets management via Vault",
            "Keep unit test coverage >90%"
        ]
        if has_critical:
            recommendations.insert(0, "CRITICAL: Fix plain passwords, exposed secrets, and access control violations before re-running audit.")

        gov_report = GovernanceReport(
            project_name=project_name,
            compliance_score=comp_score,
            security_score=sec_score,
            architecture_score=arch_score,
            overall_status=overall_status,
            violations=all_violations,
            audit_records=self.audit_engine.get_audit_trail(),
            risk_assessment=risk_matrix,
            recommendations=recommendations
        )

        md_report = self.report_builder.build_markdown_report(gov_report)
        certified = overall_status == "PASS" and not upstream_blocked

        return {
            "project_name": project_name,
            "status": overall_status,
            "certified": certified,
            "governance_report": gov_report,
            "compliance_report": comp_report,
            "report_markdown": md_report,
            "product_result": prod_res
        }
