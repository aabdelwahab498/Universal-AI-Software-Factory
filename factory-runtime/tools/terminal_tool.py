# factory-runtime/tools/terminal_tool.py
"""Terminal Tool - Isolated Subprocess Command Execution & Timeout Management."""

from __future__ import annotations
import os
import subprocess
import time
from typing import Dict, List, Any, Optional
from pathlib import Path
from dataclasses import dataclass, field


@dataclass
class TerminalExecutionResult:
    command: str
    exit_code: int
    stdout: str
    stderr: str
    duration_seconds: float
    timed_out: bool = False

    def to_dict(self) -> Dict[str, Any]:
        return {
            "command": self.command,
            "exit_code": self.exit_code,
            "stdout": self.stdout,
            "stderr": self.stderr,
            "duration_seconds": round(self.duration_seconds, 3),
            "timed_out": self.timed_out
        }


class TerminalTool:
    """Executes CLI commands in specified working directories with timeout protection and output capture."""

    def __init__(self, cwd: str, default_timeout_seconds: float = 30.0) -> None:
        self.cwd = Path(cwd).resolve()
        self.cwd.mkdir(parents=True, exist_ok=True)
        self.default_timeout_seconds = default_timeout_seconds

    def execute_command(self, command: str, timeout_seconds: Optional[float] = None) -> TerminalExecutionResult:
        timeout = timeout_seconds or self.default_timeout_seconds
        start_time = time.time()

        try:
            res = subprocess.run(
                command,
                shell=True,
                cwd=str(self.cwd),
                capture_output=True,
                text=True,
                timeout=timeout
            )
            duration = time.time() - start_time
            return TerminalExecutionResult(
                command=command,
                exit_code=res.returncode,
                stdout=res.stdout,
                stderr=res.stderr,
                duration_seconds=duration,
                timed_out=False
            )
        except subprocess.TimeoutExpired as e:
            duration = time.time() - start_time
            return TerminalExecutionResult(
                command=command,
                exit_code=124,
                stdout=e.stdout.decode() if isinstance(e.stdout, bytes) else (e.stdout or ""),
                stderr=f"Command timed out after {timeout} seconds.",
                duration_seconds=duration,
                timed_out=True
            )
        except Exception as e:
            duration = time.time() - start_time
            return TerminalExecutionResult(
                command=command,
                exit_code=1,
                stdout="",
                stderr=str(e),
                duration_seconds=duration,
                timed_out=False
            )
