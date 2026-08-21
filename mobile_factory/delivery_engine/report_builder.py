"""
Delivery Report Builder (v1.0.0)
Generates PROJECT_DELIVERY_REPORT.md containing Project Roadmap, Sprint Plan, Task Breakdown,
Agent Assignments, Risks, and Release Strategy.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.delivery_engine.models import DeliveryReport


class DeliveryReportBuilder:
    """
    Markdown report builder for Delivery Engine.
    """

    def build_markdown_report(
        self,
        report: DeliveryReport,
        progress: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Generates PROJECT_DELIVERY_REPORT.md content.

        Returns:
            Formatted Markdown string.
        """
        plan = report.project_plan
        rel = report.release_plan

        md = []
        md.append(f"# PROJECT_DELIVERY_REPORT — Project Manager & Delivery Report — {plan.project_name}")
        md.append("")
        md.append(f"**Generated At**: `{report.generated_at}`")
        md.append(f"**Delivery Status**: `{'PASSED & CERTIFIED' if report.quality_passed else 'BLOCKED'}`")
        md.append(f"**Release Version**: `{rel.version}`")
        md.append(f"**Timeline**: `{plan.timeline}`")
        md.append("")

        md.append("## 1. Project Roadmap & Objectives")
        md.append(f"- **Vision**: {plan.vision}")
        md.append("- **Key Objectives**:")
        for obj in plan.objectives:
            md.append(f"  - ✓ {obj}")
        md.append("- **Milestones**:")
        for m in plan.milestones:
            md.append(f"  - 🚩 {m}")
        md.append("")

        md.append("## 2. Epics & Business Value")
        for epic in plan.epics:
            md.append(f"### `{epic.epic_id}` — {epic.name} [{epic.business_value}]")
            md.append(f"- **Description**: {epic.description}")
            md.append("")

        md.append("## 3. Agile Sprint Planning & Velocity")
        for sprint in report.sprints:
            md.append(f"### Sprint {sprint.sprint_number}: {sprint.goal}")
            md.append(f"- **Duration**: `{sprint.duration}` (Capacity: `{sprint.capacity} SP`)")
            md.append("- **Tasks Contained**: " + ", ".join([t.title for t in sprint.tasks]))
            md.append("- **Success Criteria**: " + ", ".join(sprint.success_criteria))
            md.append("")

        md.append("## 4. Decomposed Technical Task Breakdown")
        for t in report.tasks:
            md.append(f"- **[{t.task_id}]** `{t.task_type}` — **{t.title}** (Estimate: `{t.estimate}`) — Status: `{t.status}`")
        md.append("")

        md.append("## 5. Team & AI Agent Assignments")
        for assign in report.assignments:
            md.append(f"- **{assign.task_title}** → `{assign.assigned_agent}` ({assign.required_role}) — Responsibility: *{assign.responsibility}*")
        md.append("")

        md.append("## 6. Risk Management & Mitigations")
        for r in plan.risks:
            md.append(f"- ⚠️ **{r.risk}** (Prob: `{r.probability}`, Impact: `{r.impact}`) → Mitigation: {r.mitigation}")
        md.append("")

        md.append("## 7. Autonomous Release Strategy & Deployment Checklist")
        md.append(f"- **Quality Gate**: `{rel.quality_gate}`")
        md.append(f"- **Deployment Plan**: {rel.deployment_plan}")
        md.append(f"- **Rollback Strategy**: {rel.rollback_plan}")
        md.append("")

        return "\n".join(md)
