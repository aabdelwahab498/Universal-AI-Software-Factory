"""
Autonomous Execution Pipeline Adapter (v1.0.0)
Integrates Sprint 5.4 AutonomousMigrationExecutor, SelfHealingEngine, and RefactoringFeedbackAnalyzer into pipeline execution workflows.
"""

from __future__ import annotations
from pathlib import Path
from typing import Dict, Any, Optional
from mobile_factory.core.context import ExecutionContext
from mobile_factory.models.semantic_models import SemanticProjectModel
from mobile_factory.planning.models import TransformationPlan
from mobile_factory.self_healing.executor import AutonomousMigrationExecutor
from mobile_factory.self_healing.models import ExecutedMigrationResult
from mobile_factory.self_healing.feedback_analyzer import RefactoringFeedbackAnalyzer


class AutonomousExecutionAdapter:
    """Adapter component integrating autonomous execution & self-healing into Mobile Factory Orchestration."""

    def __init__(
        self,
        executor: Optional[AutonomousMigrationExecutor] = None,
        feedback_analyzer: Optional[RefactoringFeedbackAnalyzer] = None
    ) -> None:
        self.executor = executor or AutonomousMigrationExecutor()
        self.feedback_analyzer = feedback_analyzer or RefactoringFeedbackAnalyzer()

    def execute_refactoring_plan(
        self,
        plan: TransformationPlan,
        semantic_model: SemanticProjectModel,
        workspace_root: Path,
        ctx: Optional[ExecutionContext] = None,
        force_failure_for_test: bool = False
    ) -> Dict[str, Any]:
        """
        Executes a transformation plan autonomously with self-healing and feedback analysis.

        Returns:
            Dict containing result (ExecutedMigrationResult payload) and feedback payload.
        """
        migration_res = self.executor.execute_migration(
            plan, semantic_model, workspace_root, ctx=ctx, force_failure_for_test=force_failure_for_test
        )
        feedback = self.feedback_analyzer.analyze_feedback(migration_res)

        return {
            "result": migration_res.to_dict(),
            "feedback": feedback.to_dict(),
            "status": migration_res.status
        }
