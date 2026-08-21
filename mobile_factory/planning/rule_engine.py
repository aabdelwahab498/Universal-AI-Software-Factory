"""
Safe Transformation Rules Engine (v1.0.0)
Maps engineering decisions into structured, non-destructive ChangeStep sequences.
"""

from __future__ import annotations
from typing import List, Dict, Any
from mobile_factory.planning.models import ChangeStep, AffectedComponent


class TransformationRuleEngine:
    """Rule engine constructing change step sequences for refactoring operations."""

    def generate_steps(
        self,
        action_kind: str,
        affected_components: List[AffectedComponent]
    ) -> List[ChangeStep]:
        """Generates ordered ChangeStep list for target action_kind."""
        steps: List[ChangeStep] = []
        target_files = [c.file_path for c in affected_components if c.file_path]

        if action_kind == "REFACTOR_DEPENDENCY_DIRECTION":
            steps.append(ChangeStep(
                title="Isolate Presentation Component",
                action_kind="EXTRACT_INTERFACE",
                target_files=target_files,
                description="Create domain interface abstraction to invert dependency from Domain to Presentation."
            ))
            steps.append(ChangeStep(
                title="Update Dependency Injection Binding",
                action_kind="UPDATE_DI_BINDINGS",
                target_files=target_files,
                description="Bind domain interface to concrete implementation using Riverpod/GetIt provider."
            ))

        elif action_kind == "DECOUPLE_DATA_IMPLEMENTATIONS":
            steps.append(ChangeStep(
                title="Inject Abstract Repository Interface",
                action_kind="REPLACE_CONCRETE_DEPENDENCY",
                target_files=target_files,
                description="Replace concrete Data ApiClient/Dao instances in UI presentation controllers with domain repository interfaces."
            ))

        elif action_kind == "IMPROVE_CLASS_RESPONSIBILITY":
            steps.append(ChangeStep(
                title="Extract Cohesive Sub-Service",
                action_kind="DECOMPOSE_LARGE_CLASS",
                target_files=target_files,
                description="Extract business logic into dedicated UseCase or Service class."
            ))

        elif action_kind == "INTRODUCE_REPOSITORY_ABSTRACTION":
            steps.append(ChangeStep(
                title="Create Domain Repository Contract",
                action_kind="CREATE_INTERFACE",
                target_files=target_files,
                description="Define abstract repository interface in domain layer."
            ))
            steps.append(ChangeStep(
                title="Implement Contract in Data Layer",
                action_kind="IMPLEMENT_INTERFACE",
                target_files=target_files,
                description="Update data repository class to implement the domain interface."
            ))

        else:
            steps.append(ChangeStep(
                title="Standard Structural Refactoring",
                action_kind="APPLY_CLEAN_PATTERNS",
                target_files=target_files,
                description=f"Apply standard structural improvements for action '{action_kind}'."
            ))

        return steps
