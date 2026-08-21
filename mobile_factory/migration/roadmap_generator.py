"""
Migration Roadmap Generator Engine (v1.0.0)
Formats readable MigrationRoadmap objects summarizing modernization steps for human and executive review.
"""

from __future__ import annotations
from typing import List
from mobile_factory.migration.models import MigrationStrategy, MigrationRoadmap


class MigrationRoadmapGenerator:
    """Roadmap generator component producing human-readable modernization roadmaps."""

    def generate_roadmap(self, strategy: MigrationStrategy) -> MigrationRoadmap:
        """
        Constructs a MigrationRoadmap summary from a MigrationStrategy.

        Returns:
            MigrationRoadmap detailing title, arch transformation, complexity, and step list.
        """
        title = f"Flutter Modernization Plan: {strategy.current_architecture} → {strategy.target_architecture}"

        steps: List[str] = []
        if strategy.phases:
            for p in strategy.phases:
                steps.append(f"{p.phase_number}. {p.title}: {p.description}")
        else:
            steps.append("1. Maintain current Clean Architecture standards.")

        return MigrationRoadmap(
            title=title,
            current_arch=strategy.current_architecture,
            target_arch=strategy.target_architecture,
            complexity=strategy.complexity_level,
            steps=steps,
            roadmap_id=strategy.strategy_id
        )
