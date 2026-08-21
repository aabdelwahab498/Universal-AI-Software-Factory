"""
Governance Report Builder (v1.0.0)
Generates ENTERPRISE_GOVERNANCE_REPORT.md containing Compliance Score, Security Score,
Architecture Score, Violations, Risk Matrix, Audit Trail, and Certification Status.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.governance_engine.models import GovernanceReport


class GovernanceReportBuilder:
    """
    Markdown report builder for Enterprise Governance & Compliance Engine.
    """

    def build_markdown_report(self, report: GovernanceReport) -> str:
        """
        Generates ENTERPRISE_GOVERNANCE_REPORT.md content.

        Returns:
            Formatted Markdown string.
        """
        md = []
        md.append(f"# ENTERPRISE_GOVERNANCE_REPORT — Governance & Compliance Intelligence Report — {report.project_name}")
        md.append("")
        md.append(f"**Generated At**: `{report.generated_at}`")
        md.append(f"**Governance Status**: `{'PASS' if report.overall_status == 'PASS' else 'BLOCKED'}`")
        md.append(f"**Compliance Score**: `{report.compliance_score}/100.0`")
        md.append(f"**Security Posture Score**: `{report.security_score}/100.0`")
        md.append(f"**Architecture Score**: `{report.architecture_score}/100.0`")
        md.append("")

        md.append("## 1. Executive Governance Scores")
        md.append(f"- **Overall Risk Level**: `{report.risk_assessment.overall_risk_level}`")
        md.append(f"- **Total Violations Detected**: `{len(report.violations)}`")
        md.append(f"- **Audit Records Logged**: `{len(report.audit_records)}`")
        md.append("")

        md.append("## 2. Policy & Compliance Violations")
        if report.violations:
            for v in report.violations:
                md.append(f"- ❌ **[{v.severity}]** `{v.policy_name}` ({v.category}): {v.message}")
        else:
            md.append("- ✓ **Zero Governance or Security Violations Detected.**")
        md.append("")

        md.append("## 3. Enterprise Risk Assessment Matrix")
        md.append(f"- **Overall Risk Level**: `{report.risk_assessment.overall_risk_level}`")
        md.append("- **Security Risks**: " + ", ".join(report.risk_assessment.security_risks))
        md.append("- **Technical Risks**: " + ", ".join(report.risk_assessment.technical_risks))
        md.append("- **Business Risks**: " + ", ".join(report.risk_assessment.business_risks))
        md.append("- **Mitigation Plan**:")
        for mit in report.risk_assessment.mitigation_plan:
            md.append(f"  - ✓ {mit}")
        md.append("")

        md.append("## 4. Immutable Audit Trail Evidence")
        for audit in report.audit_records:
            md.append(f"- **[{audit.timestamp}]** `{audit.actor}` → **{audit.action}**: {audit.reasoning} (*Evidence: {audit.evidence}*)")
        md.append("")

        md.append("## 5. Strategic Recommendations")
        for rec in report.recommendations:
            md.append(f"- 💡 {rec}")
        md.append("")

        return "\n".join(md)
