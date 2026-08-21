"""
Council Report Builder (v1.0.0)
Generates markdown reports: SOFTWARE_COUNCIL_REPORT.md documenting participating agents,
opinions, debate decisions, rejected alternatives, risk summaries, and final recommendations.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.software_council.models import CouncilReport, ReviewReport


class CouncilReportBuilder:
    """
    Markdown report builder for Multi-Agent Software Engineering Council.
    """

    def build_markdown_report(
        self,
        council_report: CouncilReport,
        review_report: ReviewReport,
        verification_report: Optional[Any] = None
    ) -> str:
        """
        Generates SOFTWARE_COUNCIL_REPORT.md content.

        Returns:
            Formatted Markdown string.
        """
        md = []
        md.append(f"# SOFTWARE_COUNCIL_REPORT — Multi-Agent Software Engineering Council Report — {council_report.project_name}")
        md.append("")
        md.append(f"**Generated At**: `{council_report.generated_at}`")
        md.append(f"**Architecture Alignment**: `{council_report.architecture_alignment}`")
        md.append(f"**Final Recommendation**: `{council_report.final_recommendation}`")
        md.append("")

        md.append("## 1. Participating Specialized Engineering Agents")
        for agent in council_report.participating_agents:
            md.append(f"- **{agent}**")
        md.append("")

        md.append("## 2. Engineering Council Decisions & Debates")
        for dec in council_report.decisions:
            md.append(f"### Decision ID: `{dec.decision_id}` — {dec.topic}")
            md.append(f"- **Selected Solution**: `{dec.selected_solution}`")
            md.append(f"- **Approval Status**: `{dec.approval_status}` (Confidence: {dec.confidence * 100:.1f}%)")
            md.append(f"- **Reasoning**: {dec.reasoning}")
            if dec.rejected_options:
                md.append(f"- **Rejected Alternatives**: {', '.join(dec.rejected_options)}")
            md.append("")

        md.append("## 3. Risk Summary & Mitigations")
        for r in council_report.risk_summary:
            md.append(f"- ⚠️ {r}")
        md.append("")

        md.append("## 4. Multi-Dimensional Review Scores")
        md.append(f"- **Code Quality Score**: `{review_report.code_quality_score}/100.0`")
        md.append(f"- **Architecture Score**: `{review_report.architecture_score}/100.0`")
        md.append(f"- **Security Score**: `{review_report.security_score}/100.0`")
        md.append(f"- **Performance Score**: `{review_report.performance_score}/100.0`")
        md.append(f"- **Maintainability Score**: `{review_report.maintainability_score}/100.0`")
        md.append(f"- **Review Status**: `{'PASSED' if review_report.passed else 'FAILED / BLOCKED'}`")
        md.append("")

        if verification_report:
            md.append("## 5. Downstream Verification Summary")
            md.append(f"- **Pipeline Status**: `{verification_report.status}`")
            md.append(f"- **Certified**: `{verification_report.summary.certified}`")

        return "\n".join(md)
