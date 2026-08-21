"""
Risk Analysis Engine (v1.0.0)
Evaluates project refactoring hazards based on file counts, coupling, architecture confidence, and circular dependencies.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.benchmarking.benchmark_engine import BenchmarkReport
from mobile_factory.migration.models import MigrationRisk, DependencyMigrationGraph


class RiskAnalyzer:
    """Risk analyzer assessing modernization hazards and mitigation steps."""

    def analyze_risks(
        self,
        benchmark_report: BenchmarkReport,
        dep_graph: Optional[DependencyMigrationGraph] = None
    ) -> Dict[str, Any]:
        """
        Evaluates risk level and risk items.

        Returns:
            Dict containing overall risk_level (LOW, MEDIUM, HIGH, CRITICAL), is_blocked (bool), and risks list.
        """
        risks: List[MigrationRisk] = []
        confidence = benchmark_report.architecture_confidence
        debt = benchmark_report.debt_report

        # 1. Evaluate Architecture Confidence Risk
        if confidence < 0.60:
            risks.append(MigrationRisk(
                risk_level="CRITICAL",
                reason=f"Architecture confidence ({confidence:.2f}) is below safe automation threshold (0.60).",
                affected_area="GLOBAL_ARCHITECTURE",
                mitigation="Perform manual architecture profiling and rule verification before attempt."
            ))

        # 2. Evaluate Critical Technical Debt Risk
        if debt.critical_count > 0:
            risks.append(MigrationRisk(
                risk_level="CRITICAL",
                reason=f"Discovered {debt.critical_count} critical technical debt items.",
                affected_area="CORE_SUBSYSTEMS",
                mitigation="Resolve critical debt items prior to executing automated migration."
            ))

        # 3. Evaluate High Coupling / Large File Risk
        if benchmark_report.project_profile.dart_files_count > 300:
            risks.append(MigrationRisk(
                risk_level="HIGH",
                reason=f"Large repository footprint ({benchmark_report.project_profile.dart_files_count} Dart files).",
                affected_area="SCALABILITY",
                mitigation="Execute phased feature-by-feature refactoring rather than monolithic transformation."
            ))

        # 4. Evaluate Circular Dependencies
        if dep_graph and dep_graph.circular_dependencies:
            risks.append(MigrationRisk(
                risk_level="HIGH",
                reason=f"Discovered {len(dep_graph.circular_dependencies)} circular dependency cycles.",
                affected_area="DEPENDENCY_GRAPH",
                mitigation="Decouple cyclic dependency chains before applying architecture layer shifts."
            ))

        # Determine overall risk level
        has_critical = any(r.risk_level == "CRITICAL" for r in risks)
        has_high = any(r.risk_level == "HIGH" for r in risks)
        has_medium = any(r.risk_level == "MEDIUM" for r in risks)

        if has_critical or confidence < 0.60:
            overall_risk = "CRITICAL"
            is_blocked = True
        elif has_high:
            overall_risk = "HIGH"
            is_blocked = False
        elif has_medium:
            overall_risk = "MEDIUM"
            is_blocked = False
        else:
            overall_risk = "LOW"
            is_blocked = False

            risks.append(MigrationRisk(
                risk_level="LOW",
                reason="Standard architecture transformation scope with zero critical hazards.",
                affected_area="REFACTORING_SCOPE",
                mitigation="Proceed with automated transformation under snapshot protection."
            ))

        return {
            "overall_risk": overall_risk,
            "is_blocked": is_blocked,
            "risks": risks
        }
