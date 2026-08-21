"""
Verification Pipeline (v1.0.0)
Executes autonomous verification loop:
Compile → Static Analysis → Unit Tests → Integration Tests → Repair → Recompile → Re-Test → Certification.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.code_generation.models import GeneratedProject
from mobile_factory.verification_engine.models import VerificationReport
from mobile_factory.verification_engine.compiler_engine import AutonomousCompilerEngine
from mobile_factory.verification_engine.unit_test_engine import AutonomousUnitTestEngine
from mobile_factory.verification_engine.integration_test_engine import AutonomousIntegrationTestEngine
from mobile_factory.verification_engine.static_analysis_engine import StaticCodeAnalysisEngine
from mobile_factory.verification_engine.repair_engine import AutonomousCodeRepairEngine
from mobile_factory.verification_engine.report_builder import VerificationReportBuilder


class VerificationPipeline:
    """
    Orchestrates end-to-end verification, automated repair loop, quality gate evaluation, and certification.
    """

    def __init__(
        self,
        compiler: Optional[AutonomousCompilerEngine] = None,
        unit_tester: Optional[AutonomousUnitTestEngine] = None,
        integration_tester: Optional[AutonomousIntegrationTestEngine] = None,
        static_analyzer: Optional[StaticCodeAnalysisEngine] = None,
        repair_engine: Optional[AutonomousCodeRepairEngine] = None,
        report_builder: Optional[VerificationReportBuilder] = None
    ) -> None:
        self.compiler = compiler or AutonomousCompilerEngine()
        self.unit_tester = unit_tester or AutonomousUnitTestEngine()
        self.integration_tester = integration_tester or AutonomousIntegrationTestEngine()
        self.static_analyzer = static_analyzer or StaticCodeAnalysisEngine()
        self.repair_engine = repair_engine or AutonomousCodeRepairEngine()
        self.report_builder = report_builder or VerificationReportBuilder()

    def execute_pipeline(
        self,
        application_name: str,
        projects: List[GeneratedProject],
        max_repair_attempts: int = 3
    ) -> VerificationReport:
        """
        Executes the autonomous verification and self-repair pipeline loop.

        Returns:
            VerificationReport master report.
        """
        attempts = 0
        all_repair_actions = []

        while attempts <= max_repair_attempts:
            # 1. Compile Stage
            comp_results = self.compiler.compile_solution(projects)
            comp_failures = [err for c in comp_results for err in c.errors]

            # 2. Static Analysis Stage
            static_reports = [self.static_analyzer.analyze_project(p) for p in projects]
            static_issues = [iss for r in static_reports for iss in r["issues"]]
            quality_score = min([r["quality_score"] for r in static_reports]) if static_reports else 100.0

            # 3. Unit Test Stage
            unit_results = [self.unit_tester.execute_unit_tests(p) for p in projects]
            unit_failures = any(not u.is_successful for u in unit_results)

            # 4. Integration Test Stage
            integration_results = [
                res for p in projects
                for res in self.integration_tester.execute_integration_tests(p)
            ]
            integration_failures = any(not i.is_successful for i in integration_results)

            # Combine all errors needing repair
            all_errors = list(comp_failures) + list(static_issues)
            if unit_failures:
                all_errors.append(comp_failures[0] if comp_failures else static_issues[0] if static_issues else None)
            all_errors = [e for e in all_errors if e is not None]

            # Check if all passed
            if not comp_failures and not static_issues and not unit_failures and not integration_failures:
                return self.report_builder.build_verification_report(
                    application_name=application_name,
                    compilation_results=comp_results,
                    unit_test_results=unit_results,
                    integration_test_results=integration_results,
                    repair_actions=all_repair_actions,
                    quality_score=quality_score,
                    repair_attempts_used=attempts
                )

            # If errors present and attempts left, execute Repair loop
            if attempts < max_repair_attempts and all_errors:
                attempts += 1
                for p in projects:
                    actions = self.repair_engine.attempt_automatic_repair(p, all_errors)
                    all_repair_actions.extend(actions)

                    # Check if any repair failed (irreparable)
                    if any(not a.applied_successfully for a in actions):

                        return self.report_builder.build_verification_report(
                            application_name=application_name,
                            compilation_results=comp_results,
                            unit_test_results=unit_results,
                            integration_test_results=integration_results,
                            repair_actions=all_repair_actions,
                            quality_score=quality_score,
                            repair_attempts_used=attempts
                        )
            else:
                break

        # Max attempts reached or failed
        comp_results = self.compiler.compile_solution(projects)
        unit_results = [self.unit_tester.execute_unit_tests(p) for p in projects]
        integration_results = [
            res for p in projects
            for res in self.integration_tester.execute_integration_tests(p)
        ]
        quality_score = min([self.static_analyzer.analyze_project(p)["quality_score"] for p in projects]) if projects else 0.0

        return self.report_builder.build_verification_report(
            application_name=application_name,
            compilation_results=comp_results,
            unit_test_results=unit_results,
            integration_test_results=integration_results,
            repair_actions=all_repair_actions,
            quality_score=quality_score,
            repair_attempts_used=attempts
        )
