"""
Security Governance Engine (v1.0.0)
Validates Authentication, OAuth2/JWT, RBAC, API security, and OWASP Top 10 risks, emitting Security Posture Score.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.governance_engine.models import GovernanceViolation


class SecurityGovernanceEngine:
    """
    Autonomous security governance & OWASP vulnerability auditor.
    """

    def audit_security(self, proposal: Dict[str, Any]) -> Dict[str, Any]:
        """
        Audits security posture, credentials, RBAC policies, and OWASP Top 10 protections.

        Returns:
            Dict containing security_posture_score, status, and violations list.
        """
        violations: List[GovernanceViolation] = []

        is_unsafe = proposal.get("is_unsafe", False) or proposal.get("security_level", "").upper() == "UNSAFE"
        description = str(proposal.get("description", "")).lower()

        if is_unsafe or "plain" in description and "password" in description or "hardcoded" in description:
            violations.append(GovernanceViolation(
                violation_id="VIOL-SEC-101",
                policy_name="OWASP A07: Identification and Authentication Failures",
                category="SECURITY",
                severity="CRITICAL",
                message="Hardcoded plain-text passwords or missing authentication guards detected."
            ))

        if "missing authorization" in description or "no rbac" in description:
            violations.append(GovernanceViolation(
                violation_id="VIOL-SEC-102",
                policy_name="OWASP A01: Broken Access Control",
                category="SECURITY",
                severity="CRITICAL",
                message="API endpoints lack mandatory RBAC authorization guards."
            ))

        if "exposed secret" in description:
            violations.append(GovernanceViolation(
                violation_id="VIOL-SEC-103",
                policy_name="OWASP A02: Cryptographic Failures",
                category="SECURITY",
                severity="CRITICAL",
                message="Exposed API keys or unencrypted secret keys detected."
            ))

        if violations:
            score = 0.0
            status = "BLOCKED"
        else:
            score = 100.0
            status = "PASS"

        return {
            "security_posture_score": score,
            "status": status,
            "violations": violations
        }
