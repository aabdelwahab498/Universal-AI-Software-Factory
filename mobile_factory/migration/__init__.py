"""
Mobile Factory AI Migration Strategy Engine & Autonomous Refactoring Package (v1.0.0)
Exposes AIMigrationStrategyEngine, AutonomousRefactoringPlanner, RiskAnalyzer, DependencyMapper,
MigrationRoadmapGenerator, MigrationAdapter, and migration domain models.
"""

from __future__ import annotations

from mobile_factory.migration.models import (
    MigrationPhase,
    RefactoringRecommendation,
    MigrationRisk,
    MigrationStrategy,
    DependencyMigrationGraph,
    MigrationRoadmap,
)
from mobile_factory.migration.dependency_mapper import DependencyMapper
from mobile_factory.migration.risk_analyzer import RiskAnalyzer
from mobile_factory.migration.strategy_builder import MigrationStrategyBuilder
from mobile_factory.migration.migration_engine import AIMigrationStrategyEngine
from mobile_factory.migration.refactoring_planner import AutonomousRefactoringPlanner
from mobile_factory.migration.roadmap_generator import MigrationRoadmapGenerator
from mobile_factory.migration.pipeline_adapter import MigrationAdapter

__all__ = [
    "MigrationPhase",
    "RefactoringRecommendation",
    "MigrationRisk",
    "MigrationStrategy",
    "DependencyMigrationGraph",
    "MigrationRoadmap",
    "DependencyMapper",
    "RiskAnalyzer",
    "MigrationStrategyBuilder",
    "AIMigrationStrategyEngine",
    "AutonomousRefactoringPlanner",
    "MigrationRoadmapGenerator",
    "MigrationAdapter",
]
