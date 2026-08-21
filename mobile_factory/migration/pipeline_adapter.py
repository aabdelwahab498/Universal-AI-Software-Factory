"""
Migration Pipeline Adapter (v1.0.0)
Integrates Sprint 5.3 AIMigrationStrategyEngine, AutonomousRefactoringPlanner, RiskAnalyzer, and MigrationRoadmapGenerator.
"""

from __future__ import annotations
from pathlib import Path
from typing import Dict, Any, Optional
from mobile_factory.benchmarking.benchmark_engine import BenchmarkReport
from mobile_factory.benchmarking.architecture_fingerprint import ArchitectureFingerprint
from mobile_factory.benchmarking.debt_scanner import TechnicalDebtReport
from mobile_factory.models.semantic_models import SemanticProjectModel
from mobile_factory.migration.models import MigrationStrategy, MigrationRoadmap
from mobile_factory.migration.migration_engine import AIMigrationStrategyEngine
from mobile_factory.migration.refactoring_planner import AutonomousRefactoringPlanner
from mobile_factory.migration.risk_analyzer import RiskAnalyzer
from mobile_factory.migration.roadmap_generator import MigrationRoadmapGenerator
from mobile_factory.planning.models import TransformationPlan


class MigrationAdapter:
    """Adapter wrapping migration strategy generation, refactoring planning, and risk analysis."""

    def __init__(
        self,
        strategy_engine: Optional[AIMigrationStrategyEngine] = None,
        planner: Optional[AutonomousRefactoringPlanner] = None,
        risk_analyzer: Optional[RiskAnalyzer] = None,
        roadmap_generator: Optional[MigrationRoadmapGenerator] = None
    ) -> None:
        self.strategy_engine = strategy_engine or AIMigrationStrategyEngine()
        self.planner = planner or AutonomousRefactoringPlanner()
        self.risk_analyzer = risk_analyzer or RiskAnalyzer()
        self.roadmap_generator = roadmap_generator or MigrationRoadmapGenerator()

    def run_migration_analysis(
        self,
        fingerprint: ArchitectureFingerprint,
        benchmark_report: BenchmarkReport,
        debt_report: TechnicalDebtReport,
        semantic_model: SemanticProjectModel
    ) -> Dict[str, Any]:
        """
        Executes AI migration strategy generation, risk analysis, refactoring planning, and roadmap synthesis.

        Returns:
            Dict containing strategy, plan, risk_eval, and roadmap payloads.
        """
        strategy = self.strategy_engine.generate_migration_strategy(
            fingerprint, benchmark_report, debt_report, semantic_model
        )
        plan = self.planner.plan_refactoring(strategy)
        roadmap = self.roadmap_generator.generate_roadmap(strategy)
        risk_eval = self.risk_analyzer.analyze_risks(benchmark_report)

        return {
            "strategy": strategy.to_dict(),
            "plan": plan.to_dict(),
            "roadmap": roadmap.to_dict(),
            "risk_eval": risk_eval,
            "is_blocked": risk_eval["is_blocked"]
        }
