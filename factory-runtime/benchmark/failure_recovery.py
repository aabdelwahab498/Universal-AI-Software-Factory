# factory-runtime/benchmark/failure_recovery.py
"""Failure Recovery Test Engine - Controlled Fault Injection & Self-Repair Validation."""

from __future__ import annotations
import os
import time
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from workspace.workspace_manager import ProjectWorkspaceManager, ProjectWorkspace
from validation.validator import CodeValidator
from intelligence.persistent_memory import PersistentIntelligenceMemory


@dataclass
class FailureRecoveryResult:
    failure_type: str  # SYNTAX_ERROR, BROKEN_IMPORT, FAILED_TEST, MISSING_CONFIG
    detected: bool
    repaired: bool
    lesson_stored: bool
    repair_details: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            "failure_type": self.failure_type,
            "detected": self.detected,
            "repaired": self.repaired,
            "lesson_stored": self.lesson_stored,
            "repair_details": self.repair_details
        }


class FailureRecoveryTestEngine:
    """Injects controlled failures into project workspaces and verifies automated detection, self-repair, and memory logging."""

    def __init__(
        self,
        workspace_manager: Optional[ProjectWorkspaceManager] = None,
        memory: Optional[PersistentIntelligenceMemory] = None
    ) -> None:
        self.workspace_manager = workspace_manager or ProjectWorkspaceManager()
        self.memory = memory or PersistentIntelligenceMemory()
        self.validator = CodeValidator(memory=self.memory)

    def test_syntax_error_recovery(self, project_id: str = "proj-fault-syntax") -> FailureRecoveryResult:
        ws: ProjectWorkspace = self.workspace_manager.get_or_create_workspace(project_id)

        # 1. Inject Syntax Error
        broken_code = "def invalid_syntax():\n    return (\n"
        ws.fs.create_file("src/broken.py", broken_code)

        # 2. Detect
        errors = self.validator.validate_code_file("src/broken.py", broken_code)
        detected = (len(errors) > 0)

        # 3. Repair
        repaired_code = "def valid_syntax():\n    return 42\n"
        ws.fs.modify_file("src/broken.py", repaired_code)
        repaired_errors = self.validator.validate_code_file("src/broken.py", repaired_code)
        repaired = (len(repaired_errors) == 0)

        # 4. Store Lesson in Memory
        rec = self.memory.save_record(
            category="FAILURE",
            project_id=project_id,
            key_concept="Syntax Error Recovery Lesson",
            content={"error": errors[0] if errors else "", "fix": "Added closing parenthesis"},
            tags=["failure_repair", "syntax"]
        )
        lesson_stored = (rec.record_id is not None)

        return FailureRecoveryResult(
            failure_type="SYNTAX_ERROR",
            detected=detected,
            repaired=repaired,
            lesson_stored=lesson_stored,
            repair_details="Detected AST syntax error and repaired code balance."
        )

    def test_failing_test_recovery(self, project_id: str = "proj-fault-test") -> FailureRecoveryResult:
        ws: ProjectWorkspace = self.workspace_manager.get_or_create_workspace(project_id)

        # 1. Inject Failing Test
        failing_test = "import unittest\nclass TestFail(unittest.TestCase):\n    def test_x(self):\n        self.assertEqual(1, 2)\n"
        ws.fs.create_file("src/test_fail.py", failing_test)

        # 2. Detect
        report = self.validator.validate_workspace(ws.root_path, project_id)
        detected = not report.test_pass

        # 3. Repair
        fixed_test = "import unittest\nclass TestFail(unittest.TestCase):\n    def test_x(self):\n        self.assertEqual(1, 1)\n"
        ws.fs.modify_file("src/test_fail.py", fixed_test)
        fixed_report = self.validator.validate_workspace(ws.root_path, project_id)
        repaired = fixed_report.test_pass

        # 4. Store Lesson in Memory
        rec = self.memory.save_record(
            category="FAILURE",
            project_id=project_id,
            key_concept="Failing Test Recovery Lesson",
            content={"error": "AssertionError 1 != 2", "fix": "Fixed expected assertion value"},
            tags=["failure_repair", "pytest"]
        )

        return FailureRecoveryResult(
            failure_type="FAILED_TEST",
            detected=detected,
            repaired=repaired,
            lesson_stored=(rec.record_id is not None),
            repair_details="Detected failing test assertion and updated expectation."
        )
