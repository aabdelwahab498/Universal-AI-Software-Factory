"""
Migration Strategy Builder Engine (v1.0.0)
Constructs tailored MigrationStrategy plans for LEGACY -> CLEAN_ARCHITECTURE, MVC -> MVVM, Provider -> BLoC, and Feature Restructuring.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.benchmarking.benchmark_engine import BenchmarkReport
from mobile_factory.migration.models import MigrationStrategy, MigrationPhase, MigrationRisk


class MigrationStrategyBuilder:
    """Strategy builder creating phased modernization strategies."""

    def build_legacy_to_clean(self, project_name: str, confidence: float, risks: List[MigrationRisk]) -> MigrationStrategy:
        """Builds a MigrationStrategy for LEGACY -> CLEAN_ARCHITECTURE."""
        phases = [
            MigrationPhase(
                phase_number=1,
                title="Create Domain Layer",
                description="Establish Domain entities, value objects, and repository interface contracts.",
                affected_layers=["DOMAIN"],
                affected_files=["lib/domain/"]
            ),
            MigrationPhase(
                phase_number=2,
                title="Extract Repository Interfaces",
                description="Refactor concrete data access classes into abstract interface definitions.",
                affected_layers=["DOMAIN", "DATA"],
                affected_files=["lib/domain/repositories/", "lib/data/repositories/"]
            ),
            MigrationPhase(
                phase_number=3,
                title="Move Business Logic",
                description="Extract business rules from UI widgets into pure Domain use cases.",
                affected_layers=["PRESENTATION", "DOMAIN"],
                affected_files=["lib/domain/usecases/", "lib/presentation/"]
            ),
            MigrationPhase(
                phase_number=4,
                title="Introduce Dependency Injection",
                description="Inject repository interfaces into presentation components via Service Locator or Provider.",
                affected_layers=["PRESENTATION", "CORE"],
                affected_files=["lib/core/di/", "lib/main.dart"]
            ),
            MigrationPhase(
                phase_number=5,
                title="Validation & Regression Suite",
                description="Run compilation, architecture boundary, and unit test verification suite.",
                affected_layers=["GLOBAL"],
                affected_files=["test/"]
            )
        ]

        required_changes = [
            "Extract abstract interface contracts for data operations.",
            "Decouple Presentation UI from direct Data access.",
            "Encapsulate business logic inside Domain use cases."
        ]

        return MigrationStrategy(
            project_name=project_name,
            current_architecture="LEGACY",
            target_architecture="CLEAN_ARCHITECTURE",
            migration_type="LEGACY_TO_CLEAN",
            complexity_level="MEDIUM",
            confidence_score=confidence,
            phases=phases,
            risks=risks,
            required_changes=required_changes,
            estimated_effort="2-3 Sprints"
        )

    def build_mvc_to_mvvm(self, project_name: str, confidence: float, risks: List[MigrationRisk]) -> MigrationStrategy:
        """Builds a MigrationStrategy for MVC -> MVVM."""
        phases = [
            MigrationPhase(
                phase_number=1,
                title="ViewModel Creation",
                description="Extract ViewStates and ViewModels from Controller logic.",
                affected_layers=["PRESENTATION"],
                affected_files=["lib/presentation/viewmodels/"]
            ),
            MigrationPhase(
                phase_number=2,
                title="State Separation",
                description="Bind UI Widgets to immutable ViewModel streams or ValueNotifiers.",
                affected_layers=["PRESENTATION"],
                affected_files=["lib/presentation/views/"]
            ),
            MigrationPhase(
                phase_number=3,
                title="Repository Extraction",
                description="Move network & storage calls from Controllers to Data repositories.",
                affected_layers=["DATA"],
                affected_files=["lib/data/"]
            )
        ]

        return MigrationStrategy(
            project_name=project_name,
            current_architecture="MVC",
            target_architecture="MVVM",
            migration_type="MVC_TO_MVVM",
            complexity_level="MEDIUM",
            confidence_score=confidence,
            phases=phases,
            risks=risks,
            required_changes=["Extract ViewModels from Controllers", "Separate UI ViewState"],
            estimated_effort="1-2 Sprints"
        )

    def build_provider_to_bloc(self, project_name: str, confidence: float, risks: List[MigrationRisk]) -> MigrationStrategy:
        """Builds a MigrationStrategy for Provider -> BLoC."""
        phases = [
            MigrationPhase(
                phase_number=1,
                title="BLoC Class Definition",
                description="Define Bloc, Event, and State classes for feature modules.",
                affected_layers=["PRESENTATION"],
                affected_files=["lib/presentation/blocs/"]
            ),
            MigrationPhase(
                phase_number=2,
                title="Event-State Mapping",
                description="Implement event handlers and emit immutable State snapshots.",
                affected_layers=["PRESENTATION"],
                affected_files=["lib/presentation/blocs/"]
            ),
            MigrationPhase(
                phase_number=3,
                title="Dependency Migration",
                description="Replace ChangeNotifierProviders with BlocProviders and BlocBuilders.",
                affected_layers=["PRESENTATION"],
                affected_files=["lib/presentation/views/", "lib/main.dart"]
            )
        ]

        return MigrationStrategy(
            project_name=project_name,
            current_architecture="PROVIDER",
            target_architecture="BLOC",
            migration_type="PROVIDER_TO_BLOC",
            complexity_level="MEDIUM",
            confidence_score=confidence,
            phases=phases,
            risks=risks,
            required_changes=["Define BLoC event-state pattern", "Replace ChangeNotifierProvider with BlocProvider"],
            estimated_effort="1-2 Sprints"
        )

    def build_no_migration_required(self, project_name: str, current_arch: str, confidence: float) -> MigrationStrategy:
        """Builds a MigrationStrategy when no architecture migration is required."""
        return MigrationStrategy(
            project_name=project_name,
            current_architecture=current_arch,
            target_architecture=current_arch,
            migration_type="NO_MIGRATION_REQUIRED",
            complexity_level="LOW",
            confidence_score=confidence,
            phases=[],
            risks=[],
            required_changes=[],
            estimated_effort="0 Sprints"
        )
