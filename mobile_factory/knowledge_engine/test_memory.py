"""
Test Memory (v1.0.0)
Indexes historical test suites, test types, code coverage metrics, and performance/security benchmarks.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.knowledge_engine.models import TestKnowledge


class TestMemory:
    """
    Stores historical test telemetry and suite coverage.
    """

    def __init__(self) -> None:
        self.tests: Dict[str, TestKnowledge] = {}

    def store_test(self, test: TestKnowledge) -> None:
        self.tests[test.test_id] = test

    def find_tests_by_type(self, test_type: str) -> List[TestKnowledge]:
        return [t for t in self.tests.values() if t.test_type.lower() == test_type.lower()]

    def list_all_tests(self) -> List[TestKnowledge]:
        return list(self.tests.values())
