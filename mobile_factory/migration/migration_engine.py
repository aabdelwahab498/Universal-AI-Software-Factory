"""
AI Migration Strategy Engine Facade (v1.0.0)
Analyzes architecture fingerprints, benchmark reports, and technical debt scans to produce tailored MigrationStrategy plans.
"""

from __future__ import annotations
from typing import Dict, Any, Optional
from mobile_factory.benchmarking.benchmark_engine import BenchmarkReport
from mobile_factory.benchmarking.architecture_fingerprint import ArchitectureFingerprint
from mobile_factory.benchmarking.debt_scanner import TechnicalDebtReport
from mobile_factory.models.semantic_models import SemanticProjectModel
from mobile_factory.migration.models import MigrationStrategy
from mobile_factory.migration.dependency_mapper import DependencyMapper
from mobile_factory.migration.risk_analyzer import RiskAnalyzer
from mobile_factory.migration.strategy_builder import MigrationStrategyBuilder


class AIMigrationStrategyEngine:
    """
    Facade: AIMigrationStrategyEngine

    Responsibilities:
        Analyzes current architecture state and technical debt.
        Runs DependencyMapper and RiskAnalyzer.
        Generates tailored MigrationStrategy (LEGACY -> CLEAN, MVC -> MVVM, Provider -> BLoC, NO_MIGRATION_REQUIRED).
    """

    def __init__(
        self,
        dep_mapper: Optional[DependencyMapper] = None,
        risk_analyzer: Optional[RiskAnalyzer] = None,
        strategy_builder: Optional[MigrationStrategyBuilder] = None
    ) -> None:
        self.dep_mapper = dep_mapper or DependencyMapper()
        self.risk_analyzer = risk_analyzer or RiskAnalyzer()
        self.strategy_builder = strategy_builder or MigrationStrategyBuilder()

    def generate_migration_strategy(
        self,
        fingerprint: ArchitectureFingerprint,
        benchmark_report: BenchmarkReport,
        debt_report: TechnicalDebtReport,
        semantic_model: SemanticProjectModel
    ) -> MigrationStrategy:
        """
        Generates an AI Migration Strategy tailored to the repository's architecture state.

        Returns:
            MigrationStrategy detailing current arch, target arch, phases, risks, and estimated effort.
        """
        # 1. Map dependencies
        dep_graph = self.dep_mapper.map_dependencies(semantic_model, debt_report)

        # 2. Analyze risks
        risk_eval = self.risk_analyzer.analyze_risks(benchmark_report, dep_graph)
        risks = risk_eval["risks"]

        project_name = benchmark_report.project_name
        current_arch = fingerprint.architecture_type
        confidence = fingerprint.confidence_score

        # 3. Select appropriate strategy builder path
        if current_arch == "CLEAN_ARCHITECTURE" and debt_report.total_debt_items == 0:
            return self.strategy_builder.build_no_migration_required(project_name, current_arch, confidence)

        if current_arch == "PROVIDER":
            return self.strategy_builder.build_provider_to_bloc(project_name, confidence, risks)

        if current_arch == "MVC":
            return self.strategy_builder.build_mvc_to_mvvm(project_name, confidence, risks)

        # Default / LEGACY -> CLEAN_ARCHITECTURE
        return self.strategy_builder.build_legacy_to_clean(project_name, confidence, risks)
