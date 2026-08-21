"""
Product Report Builder (v1.0.0)
Generates PRODUCT_INTELLIGENCE_REPORT.md containing Product Vision, Personas, User Journeys,
Feature Map, User Stories, MVP Roadmap, Risks, and Recommendations.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.product_intelligence.models import ProductAnalysisReport


class ProductReportBuilder:
    """
    Markdown report builder for Product Intelligence Engine.
    """

    def build_markdown_report(
        self,
        analysis_report: ProductAnalysisReport,
        strategy: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Generates PRODUCT_INTELLIGENCE_REPORT.md content.

        Returns:
            Formatted Markdown string.
        """
        prd = analysis_report.prd
        vision = prd.vision

        md = []
        md.append(f"# PRODUCT_INTELLIGENCE_REPORT — Product Intelligence & Requirements Document — {vision.product_name}")
        md.append("")
        md.append(f"**Generated At**: `{analysis_report.generated_at}`")
        md.append(f"**Quality Gate Status**: `{'PASSED' if analysis_report.quality_passed else 'FAILED'}`")
        md.append(f"**Completeness Score**: `{analysis_report.completeness_score}/100.0`")
        md.append("")

        md.append("## 1. Executive Product Vision")
        md.append(f"- **Product Name**: `{vision.product_name}`")
        md.append(f"- **Problem Statement**: {vision.problem_statement}")
        md.append(f"- **Target Market**: {vision.target_market}")
        md.append(f"- **Business Goal**: {vision.business_goal}")
        md.append(f"- **Value Proposition**: {vision.value_proposition}")
        md.append("- **Success Metrics**: " + ", ".join(vision.success_metrics))
        md.append("")

        md.append("## 2. Target User Personas")
        for persona in prd.personas:
            md.append(f"### Persona: `{persona.name}` ({persona.role})")
            md.append(f"- **Technical Level**: `{persona.technical_level}`")
            md.append(f"- **Goals**: {', '.join(persona.goals)}")
            md.append(f"- **Frustrations**: {', '.join(persona.frustrations)}")
            md.append(f"- **Behaviors**: {', '.join(persona.behaviors)}")
            md.append("")

        md.append("## 3. User Journey Maps")
        for journey in prd.journeys:
            md.append(f"### Journey for `{journey.persona}`")
            md.append(f"- **Lifecycle Stages**: {' → '.join(journey.stages)}")
            md.append("")

        md.append("## 4. MoSCoW Feature Map & Prioritization")
        for feat in prd.features:
            md.append(f"### Feature: `{feat.feature_name}` [{feat.priority}]")
            md.append(f"- **Description**: {feat.description}")
            md.append(f"- **User Value**: {feat.user_value}")
            md.append(f"- **Complexity**: `{feat.complexity}`")
            if feat.dependencies:
                md.append(f"- **Dependencies**: {', '.join(feat.dependencies)}")
            md.append("")

        md.append("## 5. Epic & User Stories")
        for story in prd.stories:
            md.append(f"#### Story: [{story.epic_name}] As a `{story.actor}`, I want `{story.capability}`, so that `{story.benefit}`.")
            md.append("- **Acceptance Criteria**:")
            for ac in story.acceptance_criteria:
                md.append(f"  - ✓ {ac}")
            md.append("")

        if strategy:
            md.append("## 6. MVP Scope & Phased Strategy Roadmap")
            md.append(f"- **MVP Scope**: {', '.join(strategy.get('mvp_scope', []))}")
            md.append("- **Phased Execution Roadmap**:")
            for phase in strategy.get("phased_roadmap", []):
                md.append(f"  - **{phase['phase']}** ({phase['duration']}): {phase['focus']}")
            md.append("")

            md.append("## 7. Risk Matrix & Mitigations")
            for r in strategy.get("risk_matrix", []):
                md.append(f"- ⚠️ **{r['risk']}** (Impact: `{r['impact']}`) → Mitigation: {r['mitigation']}")
            md.append("")

        return "\n".join(md)
