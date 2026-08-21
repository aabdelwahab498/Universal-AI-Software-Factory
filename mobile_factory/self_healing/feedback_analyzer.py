"""
Refactoring Feedback Analyzer (v1.0.0)
Analyzes execution outcomes to derive learning feedback and recommended transformation improvements.
"""

from __future__ import annotations
from typing import Dict, Any, Optional
from mobile_factory.self_healing.models import RefactoringFeedback, ExecutedMigrationResult


class RefactoringFeedbackAnalyzer:
    """Feedback analyzer deriving learning metrics and recommendations from execution results."""

    def analyze_feedback(
        self,
        migration_result: ExecutedMigrationResult,
        migration_type: str = "LEGACY_TO_CLEAN"
    ) -> RefactoringFeedback:
        """
        Analyzes an ExecutedMigrationResult to generate a RefactoringFeedback object.

        Returns:
            RefactoringFeedback detailing success status, failure causes, and actionable improvements.
        """
        is_success = migration_result.status in ["COMPLETED", "HEALED"]
        failure_reason = ""
        recommendation = ""

        if not is_success:
            failure_reason = "; ".join(migration_result.errors) if migration_result.errors else "Validation gate failure."
            recommendation = "Enforce stricter AST pre-compilation validation prior to code generation."
        elif migration_result.status == "HEALED":
            recommendation = "Automatically inject missing import headers during AST code generation phase."
        else:
            recommendation = "Migration executed cleanly without requiring self-healing interventions."

        return RefactoringFeedback(
            migration_type=migration_type,
            success=is_success,
            failure_reason=failure_reason,
            recommended_improvement=recommendation
        )
