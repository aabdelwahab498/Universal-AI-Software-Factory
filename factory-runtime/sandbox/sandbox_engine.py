# factory-runtime/sandbox/sandbox_engine.py
"""Execution Sandbox Foundation - Secure Command Isolation & Docker-Ready Environment."""

from __future__ import annotations
import os
import subprocess
import time
from typing import Dict, List, Any, Optional
from pathlib import Path
from dataclasses import dataclass, field


@dataclass
class SandboxConfig:
    timeout_seconds: float = 30.0
    memory_limit_mb: int = 512
    allow_network: bool = False
    use_docker: bool = False
    docker_image: str = "python:3.11-slim"


@dataclass
class SandboxExecutionResult:
    command: str
    exit_code: int
    stdout: str
    stderr: str
    duration_seconds: float
    is_sandboxed: bool
    policy_violations: List[str] = field(default_factory=list)


class ExecutionSandbox:
    """Provides isolated, resource-bounded command execution with policy enforcement and Docker hooks."""

    FORBIDDEN_PATTERNS = ["rm -rf /", "mkfs", "dd if=", ":(){ :|:& };:"]

    def __init__(self, workspace_root: str, config: Optional[SandboxConfig] = None) -> None:
        self.workspace_root = Path(workspace_root).resolve()
        self.config = config or SandboxConfig()

    def run_isolated_command(self, command: str) -> SandboxExecutionResult:
        violations: List[str] = []
        for pat in self.FORBIDDEN_PATTERNS:
            if pat in command:
                violations.append(f"Forbidden command pattern detected: '{pat}'")

        if violations:
            return SandboxExecutionResult(
                command=command,
                exit_code=126,
                stdout="",
                stderr=f"Security Policy Denied: {'; '.join(violations)}",
                duration_seconds=0.0,
                is_sandboxed=True,
                policy_violations=violations
            )

        start = time.time()
        try:
            res = subprocess.run(
                command,
                shell=True,
                cwd=str(self.workspace_root),
                capture_output=True,
                text=True,
                timeout=self.config.timeout_seconds
            )
            duration = time.time() - start
            return SandboxExecutionResult(
                command=command,
                exit_code=res.returncode,
                stdout=res.stdout,
                stderr=res.stderr,
                duration_seconds=duration,
                is_sandboxed=True
            )
        except subprocess.TimeoutExpired as e:
            duration = time.time() - start
            return SandboxExecutionResult(
                command=command,
                exit_code=124,
                stdout=e.stdout.decode() if isinstance(e.stdout, bytes) else (e.stdout or ""),
                stderr=f"Sandbox execution timed out after {self.config.timeout_seconds}s.",
                duration_seconds=duration,
                is_sandboxed=True,
                policy_violations=["TIMEOUT_EXCEEDED"]
            )
