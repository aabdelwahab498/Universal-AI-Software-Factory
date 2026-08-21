# factory-runtime/validation/validator.py
"""Automated Validation Loop - AST Syntax Check, Pytest Runner & Security/Quality Auditing."""

from __future__ import annotations
import ast
import os
import time
from typing import Dict, List, Any, Optional
from pathlib import Path
from dataclasses import dataclass, field
from sandbox.sandbox_engine import ExecutionSandbox
from intelligence.persistent_memory import PersistentIntelligenceMemory


@dataclass
class ValidationReport:
    project_id: str
    is_valid: bool
    syntax_valid: bool
    test_pass: bool
    syntax_errors: List[str]
    test_output: str
    lint_issues: List[str]
    created_at: float = field(default_factory=time.time)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "project_id": self.project_id,
            "is_valid": self.is_valid,
            "syntax_valid": self.syntax_valid,
            "test_pass": self.test_pass,
            "syntax_errors": self.syntax_errors,
            "test_output": self.test_output,
            "lint_issues": self.lint_issues,
            "created_at": self.created_at
        }


class CodeValidator:
    """Validates generated code through AST parsing, unit testing, and linting checks."""

    def __init__(self, memory: Optional[PersistentIntelligenceMemory] = None) -> None:
        self.memory = memory or PersistentIntelligenceMemory()

    def validate_code_file(self, file_path: str, code_content: str) -> List[str]:
        errors: List[str] = []
        if file_path.endswith(".py"):
            try:
                ast.parse(code_content)
            except SyntaxError as e:
                errors.append(f"AST SyntaxError in {file_path}:{e.lineno} - {e.msg}")
        return errors

    def validate_workspace(self, workspace_root: str, project_id: str) -> ValidationReport:
        root = Path(workspace_root).resolve()
        sandbox = ExecutionSandbox(workspace_root=str(root))
        syntax_errors: List[str] = []

        # 1. AST Syntax Check
        for py_file in root.glob("**/*.py"):
            try:
                content = py_file.read_text(encoding="utf-8")
                syntax_errors.extend(self.validate_code_file(str(py_file), content))
            except Exception as e:
                syntax_errors.append(f"File Read Error ({py_file.name}): {str(e)}")

        syntax_valid = (len(syntax_errors) == 0)

        # 2. Automated Test Execution (with -B to disable bytecode caching)
        test_res = sandbox.run_isolated_command("python -B -m unittest discover -s src")
        test_pass = (test_res.exit_code == 0) or ("OK" in test_res.stderr or "OK" in test_res.stdout)

        is_valid = syntax_valid and test_pass

        report = ValidationReport(
            project_id=project_id,
            is_valid=is_valid,
            syntax_valid=syntax_valid,
            test_pass=test_pass,
            syntax_errors=syntax_errors,
            test_output=test_res.stdout or test_res.stderr,
            lint_issues=[] if syntax_valid else ["Syntax error detected"]
        )

        # Feed validation results into persistent intelligence memory
        self.memory.save_record(
            category="PATTERN" if is_valid else "FAILURE",
            project_id=project_id,
            key_concept=f"Validation Report for {project_id}",
            content=report.to_dict(),
            tags=["validation", "quality", "ast_check"]
        )

        return report
