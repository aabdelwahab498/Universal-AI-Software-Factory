"""
Validation Planner Engine (v1.0.0)
Generates required validation steps for post-transformation verification.
"""

from __future__ import annotations
from typing import List
from mobile_factory.planning.models import ValidationRequirement, AffectedComponent


class ValidationPlanner:
    """Planner component generating mandatory validation steps for transformation execution."""

    def plan_validations(
        self,
        affected_components: List[AffectedComponent]
    ) -> List[ValidationRequirement]:
        """Generates list of ValidationRequirements tailored to affected components."""
        validations: List[ValidationRequirement] = []

        # 1. Compilation Check (Always required)
        validations.append(ValidationRequirement(
            step_name="RUN_BUILD_CHECK",
            description="Execute flutter analyze / dart analyze to verify zero compilation or syntax errors.",
            validation_type="COMPILATION"
        ))

        # 2. Unit Tests
        validations.append(ValidationRequirement(
            step_name="RUN_UNIT_TESTS",
            description="Execute flutter test across domain and data layer unit tests.",
            validation_type="UNIT_TEST"
        ))

        # 3. Dependency Graph Verification
        validations.append(ValidationRequirement(
            step_name="VERIFY_DEPENDENCY_GRAPH",
            description="Re-run SemanticGraph analysis to confirm dependency direction violations are resolved.",
            validation_type="GRAPH_VERIFICATION"
        ))

        # 4. Widget Tests (if Presentation layer is affected)
        has_pres = any(c.layer == "PRESENTATION" for c in affected_components)
        if has_pres:
            validations.append(ValidationRequirement(
                step_name="RUN_WIDGET_TESTS",
                description="Execute UI widget test suite to verify presentation layer regression safety.",
                validation_type="WIDGET_TEST"
            ))

        return validations
