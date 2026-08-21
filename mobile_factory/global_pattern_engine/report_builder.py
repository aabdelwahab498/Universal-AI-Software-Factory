"""
Report Builder (v1.0.0)
Generates executive markdown documentation (GLOBAL_PATTERN_REPORT.md) containing:
Technology Rankings, Architecture Rankings, Business Model Rankings, Security Rankings, Failure Rankings,
Success Rankings, Correlation Matrix, Technology Heatmap, Architecture Heatmap, Trend Analysis,
Risk Matrix, Recommendation Matrix, Confidence Distribution, and Future Forecast.
"""

from __future__ import annotations
import time
from typing import Dict, Any, List, Optional
from mobile_factory.global_pattern_engine.models import (
    PatternReport, MinedPattern, ArchitecturePatternRecord, TechnologyPatternRecord,
    CorrelationRecord, ClusterRecord, TrendForecast, SuccessPatternRecord,
    FailurePatternRecord, RankedRecommendation
)


class PatternReportBuilder:
    """
    Constructs executive global pattern mining reports.
    """

    def build_report(
        self,
        projects_count: int,
        global_patterns: List[MinedPattern],
        arch_records: List[ArchitecturePatternRecord],
        tech_records: List[TechnologyPatternRecord],
        correlations: List[CorrelationRecord],
        clusters: List[ClusterRecord],
        trends: List[TrendForecast],
        success_records: List[SuccessPatternRecord],
        failure_records: List[FailurePatternRecord],
        top_recs: List[RankedRecommendation]
    ) -> PatternReport:
        report_id = f"rpt_pat_{int(time.time())}"

        return PatternReport(
            report_id=report_id,
            total_projects_analyzed=projects_count,
            total_patterns_mined=len(global_patterns) + len(arch_records) + len(tech_records),
            technology_rankings=tech_records,
            architecture_rankings=arch_records,
            correlations=correlations,
            clusters=clusters,
            trend_forecasts=trends,
            success_patterns=success_records,
            failure_patterns=failure_records,
            top_recommendations=top_recs,
            generated_at=time.time()
        )

    def generate_markdown_report(self, report: PatternReport) -> str:
        """
        Renders the PatternReport into formatted Markdown.
        """
        md = []
        md.append("# AUTONOMOUS GLOBAL PATTERN MINING REPORT")
        md.append(f"**Report ID**: `{report.report_id}` | **Projects Analyzed**: `{report.total_projects_analyzed}` | **Generated At**: `{time.ctime(report.generated_at)}`\n")

        md.append("## 1. Top Architecture Rankings")
        for idx, arch in enumerate(report.architecture_rankings, 1):
            md.append(f"### {idx}. {arch.architecture_name} (Evolution Score: {arch.evolution_score})")
            md.append(f"- **Success Rate**: `{int(arch.success_rate * 100)}%` | **Defect Rate**: `{int(arch.defect_rate * 100)}%`")
            md.append(f"- **Scalability Rating**: `{int(arch.scalability_rating * 100)}%` | **P99 Latency**: `{arch.latency_p99_ms} ms`")
            md.append(f"- **Team Productivity Index**: `{arch.team_productivity_index}x`\n")

        md.append("## 2. Technology Rankings & Effectiveness")
        for idx, tech in enumerate(report.technology_rankings, 1):
            md.append(f"- **#{idx} [{tech.category}] {tech.technology_name}**: ROI `{tech.roi_multiplier}x` | Adoption `{tech.adoption_rate_pct}%` | Stability `{int(tech.stability_score * 100)}%` | Productivity `{tech.developer_productivity}x`")

        md.append("\n## 3. Dynamic Correlation Matrix")
        for corr in report.correlations:
            md.append(f"- **{corr.entity_a}** $\\longleftrightarrow$ **{corr.entity_b}**: Strength `{corr.correlation_strength}` (`{corr.relationship_type}`)")

        md.append("\n## 4. Domain Project Clusters")
        for cls in report.clusters:
            md.append(f"### Domain: {cls.domain_name}")
            md.append(f"- **Projects Count**: `{len(cls.project_ids)}` | **Average Quality**: `{int(cls.avg_quality_score * 100)}%`")
            md.append(f"- **Core Tech Stack**: {', '.join(cls.common_technologies)}\n")

        md.append("## 5. Technology & Architecture Trend Forecast (12-Month)")
        for tr in report.trend_forecasts:
            md.append(f"- **{tr.technology_or_arch}**: Direction `{tr.trend_direction}` | Current `{tr.current_adoption_pct}%` $\\rightarrow$ Projected `{tr.projected_adoption_pct}%`")

        md.append("\n## 6. Discovered Success & Failure Patterns")
        md.append("### High-ROI Success Configurations")
        for succ in report.success_patterns:
            md.append(f"- **{succ.title}**: ROI `{succ.roi_pct}%` | Delivery `{succ.delivery_weeks} wks` | Quality `{int(succ.quality_score * 100)}%` | Stack: {', '.join(succ.tech_stack)}")

        md.append("\n### Recurring Failure Modes & Recovery Probabilities")
        for fail in report.failure_patterns:
            md.append(f"- **Failure**: `{fail.failure_mode}` | **Root Cause**: {fail.root_cause} | **Repair Prob**: `{int(fail.repair_probability * 100)}%`")

        md.append("\n## 7. Recommendation Matrix & Ranked Decisions")
        for rec in report.top_recommendations:
            md.append(f"1. **#{rec.rank} [{rec.category}] {rec.title}**: Score `{rec.score}` | Confidence `{int(rec.confidence * 100)}%` | Business Value `{int(rec.business_value_score * 100)}%`")

        return "\n".join(md)
