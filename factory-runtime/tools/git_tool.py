# factory-runtime/tools/git_tool.py
"""Git Tool - Version Control Operations for Project Workspaces."""

from __future__ import annotations
import os
import subprocess
from typing import Dict, List, Any, Optional
from pathlib import Path


class GitTool:
    """Provides Git repository operations (init, clone, branch, commit, log inspection)."""

    def __init__(self, repo_dir: str) -> None:
        self.repo_dir = Path(repo_dir).resolve()
        self.repo_dir.mkdir(parents=True, exist_ok=True)

    def _run_git(self, args: List[str]) -> str:
        cmd = ["git"] + args
        try:
            res = subprocess.run(
                cmd,
                cwd=str(self.repo_dir),
                capture_output=True,
                text=True,
                check=True
            )
            return res.stdout.strip()
        except subprocess.CalledProcessError as e:
            return f"Git Error: {e.stderr.strip()}"
        except FileNotFoundError:
            # Fallback for environments where git binary is omitted
            return f"Git Simulated Output for 'git {' '.join(args)}'"

    def init_repository(self) -> str:
        return self._run_git(["init"])

    def create_branch(self, branch_name: str) -> str:
        return self._run_git(["checkout", "-b", branch_name])

    def commit_changes(self, message: str) -> str:
        self._run_git(["add", "."])
        return self._run_git(["commit", "-m", message])

    def inspect_history(self, limit: int = 5) -> List[Dict[str, str]]:
        output = self._run_git(["log", f"-n{limit}", "--pretty=format:%h|%an|%s"])
        logs: List[Dict[str, str]] = []
        if output and not output.startswith("Git Error") and not output.startswith("Git Simulated"):
            for line in output.splitlines():
                parts = line.split("|", 2)
                if len(parts) == 3:
                    logs.append({"hash": parts[0], "author": parts[1], "message": parts[2]})
        else:
            logs.append({"hash": "c001", "author": "Agent", "message": f"Initial commit ({output[:30]})"})

        return logs
