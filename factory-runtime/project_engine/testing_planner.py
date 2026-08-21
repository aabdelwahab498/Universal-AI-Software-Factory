from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional

@dataclass
class TestingPlan:
    unit_test_framework: str
    integration_test_framework: str
    e2e_framework: str
    coverage_target: float = 85.0
    quality_gates: List[str] = field(default_factory=list)

class TestingPlanner:
    """
    Generates test strategies, quality gate thresholds, and test frameworks across unit, integration, and E2E tiers.
    """
    def plan_testing(self) -> TestingPlan:
        return TestingPlan(
            unit_test_framework="pytest / unittest / Jest",
            integration_test_framework="Testcontainers / Playwright API",
            e2e_framework="Playwright / Cypress",
            coverage_target=85.0,
            quality_gates=[
                "Minimum 85% Code Coverage",
                "Zero Critical Security Vulnerabilities",
                "Clean Lint & Static Analysis Checks",
                "Build & Test Execution Time < 5 minutes"
            ]
        )
