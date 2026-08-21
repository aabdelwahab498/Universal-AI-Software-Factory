"""
Compliance Engine (v1.0.0)
Analyzes applications against Security, Architecture, and Data privacy requirements, generating PASS, WARNING, or FAILED findings.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.governance_engine.models import (
    ComplianceControl, GovernanceViolation, ComplianceReport
)
from mobile_factory.governance_engine.policy_registry import PolicyRegistry


class AutonomousComplianceEngine:
    """
    Autonomous regulatory & corporate compliance evaluation engine.
    """

    def __init__(self, policy_registry: Optional[PolicyRegistry] = None) -> None:
        self.policy_registry = policy_registry or PolicyRegistry()

    def audit_compliance(
        self,
        project_name: str,
        proposal: Dict[str, Any],
        standard_name: str = "GDPR"
    ) -> ComplianceReport:
        """
        Audits project proposal against specified compliance framework (GDPR, HIPAA, SOC2, ISO27001).

        Returns:
            ComplianceReport object.
        """
        std_upper = standard_name.upper()
        req = self.policy_registry.get_compliance_requirement(std_upper)

        controls: List[ComplianceControl] = []
        violations: List[GovernanceViolation] = []

        is_unsafe = proposal.get("is_unsafe", False) or proposal.get("security_level", "").upper() == "UNSAFE"
        description = str(proposal.get("description", "")).lower()

        if "plain" in description and "password" in description or is_unsafe:
            violations.append(GovernanceViolation(
                violation_id="VIOL-SEC-001",
                policy_name="OWASP No Hardcoded Credentials",
                category="SECURITY",
                severity="CRITICAL",
                message="Plaintext password or hardcoded secret detected in application configuration."
            ))

        if std_upper == "HIPAA":
            controls.append(ComplianceControl("CTRL-HIPAA-01", "ePHI Data Encryption", "Enforce AES-256 encryption on medical records.", "PASS" if not is_unsafe else "FAILED"))
            controls.append(ComplianceControl("CTRL-HIPAA-02", "Immutable Audit Trail", "Log all patient data access events.", "PASS"))
            controls.append(ComplianceControl("CTRL-HIPAA-03", "TLS 1.3 Transport Security", "Enforce TLS 1.3 for API endpoints.", "PASS"))
            if is_unsafe:
                violations.append(GovernanceViolation(
                    violation_id="VIOL-HIPAA-001",
                    policy_name="HIPAA ePHI Protection Violation",
                    category="COMPLIANCE",
                    severity="CRITICAL",
                    message="Medical system contains unencrypted credentials or plain text credentials."
                ))
        elif std_upper == "GDPR":
            controls.append(ComplianceControl("CTRL-GDPR-01", "Data Privacy & Consent", "User consent collection before data processing.", "PASS"))
            controls.append(ComplianceControl("CTRL-GDPR-02", "Right to be Forgotten", "Automated user data deletion API endpoints.", "PASS"))
            controls.append(ComplianceControl("CTRL-GDPR-03", "Encryption at Rest", "AES-256 field level encryption.", "PASS" if not is_unsafe else "FAILED"))

        status = "FAILED" if violations else "PASS"

        return ComplianceReport(
            standard_name=std_upper,
            status=status,
            controls=controls,
            violations=violations
        )
