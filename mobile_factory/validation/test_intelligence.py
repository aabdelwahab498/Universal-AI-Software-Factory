"""
Test Intelligence Foundation (v1.0.0)
Scans project test suites and generates post-transformation test verification requirements.
"""

from __future__ import annotations
from pathlib import Path
from typing import List, Optional
from mobile_factory.validation.models import TestValidationResult


class FlutterTestAnalyzer:
    """Analyzer discovering existing unit, widget, and integration test suites."""

    def analyze_tests(self, workspace_root: Optional[Path]) -> TestValidationResult:
        """Scans test directory for unit and widget tests."""
        unit_count = 0
        widget_count = 0

        if workspace_root and workspace_root.exists():
            test_dir = workspace_root / "test"
            if test_dir.exists():
                for p in test_dir.rglob("*_test.dart"):
                    try:
                        content = p.read_text(encoding="utf-8")
                        if "testWidgets(" in content or "WidgetTester" in content:
                            widget_count += 1
                        else:
                            unit_count += 1
                    except Exception:
                        unit_count += 1

        req_checks = ["RUN_BUILD_CHECK", "RUN_UNIT_TESTS"]
        if widget_count > 0:
            req_checks.append("RUN_WIDGET_TESTS")

        return TestValidationResult(
            detected_unit_tests=unit_count,
            detected_widget_tests=widget_count,
            required_checks=req_checks
        )


class TestValidationPlanner:
    """Planner component managing test verification requirements."""

    def __init__(self, test_analyzer: Optional[FlutterTestAnalyzer] = None) -> None:
        self.test_analyzer = test_analyzer or FlutterTestAnalyzer()

    def plan_test_validation(self, workspace_root: Optional[Path]) -> TestValidationResult:
        """Plans test validation requirements based on workspace test suites."""
        return self.test_analyzer.analyze_tests(workspace_root)
