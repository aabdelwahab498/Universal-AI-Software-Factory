"""
Autonomous Refactoring Planner (v1.0.0)
Converts high-level MigrationStrategy objects into actionable, strongly typed TransformationPlan instances.
"""

from __future__ import annotations
from typing import List, Optional
from mobile_factory.planning.models import (
    TransformationPlan, ChangeRequest, ChangeStep, AffectedComponent,
    RiskAssessment, ValidationRequirement, RollbackStrategy
)
from mobile_factory.migration.models import MigrationStrategy


class AutonomousRefactoringPlanner:
    """Planner component translating MigrationStrategy phases into executable TransformationPlans."""

    def plan_refactoring(self, strategy: MigrationStrategy) -> TransformationPlan:
        """
        Translates a MigrationStrategy into a TransformationPlan compatible with ChangePlanningEngine and DartCodeGenerationEngine.

        Returns:
            TransformationPlan specifying request, change steps, affected components, and risk assessment.
        """
        request = ChangeRequest(
            decision_id=strategy.strategy_id,
            action_kind="REFACTOR_DEPENDENCY_DIRECTION" if strategy.migration_type != "NO_MIGRATION_REQUIRED" else "MAINTAIN_ARCHITECTURE",
            reasoning=f"Modernize codebase architecture from {strategy.current_architecture} to {strategy.target_architecture}.",
            priority="HIGH"
        )

        steps: List[ChangeStep] = []
        affected: List[AffectedComponent] = []

        for phase in strategy.phases:
            step = ChangeStep(
                title=f"Phase {phase.phase_number}: {phase.title}",
                action_kind="CREATE_INTERFACE" if phase.phase_number == 1 else "IMPLEMENT_INTERFACE",
                target_files=phase.affected_files if phase.affected_files else ["lib/domain/i_repository.dart"],
                description=phase.description
            )
            steps.append(step)

            for layer in phase.affected_layers:
                affected.append(AffectedComponent(
                    component_name=f"Layer_{layer}",
                    file_path=phase.affected_files[0] if phase.affected_files else "lib/",
                    layer=layer,
                    impact_type="MODIFIED"
                ))

        if not steps:
            steps.append(ChangeStep(
                title="Maintain Architecture",
                action_kind="NO_ACTION_REQUIRED",
                target_files=[],
                description="Architecture adheres cleanly to target standards."
            ))

        risk_level = "HIGH" if any(r.risk_level in ["HIGH", "CRITICAL"] for r in strategy.risks) else "MEDIUM"
        if strategy.migration_type == "NO_MIGRATION_REQUIRED":
            risk_level = "LOW"

        risk_assessment = RiskAssessment(
            risk_level=risk_level,
            risk_score=0.30 if risk_level == "LOW" else 0.65,
            risk_factors=[r.reason for r in strategy.risks],
            mitigations=[r.mitigation for r in strategy.risks]
        )

        val_req = ValidationRequirement(
            step_name="Verify Architecture Boundaries",
            description="Run compilation and boundary graph verification suite.",
            validation_type="COMPILATION"
        )

        rollback_strat = RollbackStrategy(
            strategy_name="RESTORE_WORKSPACE_SNAPSHOT",
            isolation_level="GIT_SNAPSHOT",
            checkpoint_type="PRE_TRANSFORMATION",
            restoration_steps=["Restore pre-transformation file snapshots from WorkspaceSnapshotManager."]
        )

        return TransformationPlan(
            project_name=strategy.project_name,
            request=request,
            steps=steps,
            affected_components=affected,
            risk=risk_assessment,
            validation_requirements=[val_req],
            rollback_strategy=rollback_strat,
            confidence=strategy.confidence_score,
            plan_id=strategy.strategy_id
        )
