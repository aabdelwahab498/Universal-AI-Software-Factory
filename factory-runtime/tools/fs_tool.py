# factory-runtime/tools/fs_tool.py
"""File System Tool - Secure File Operations within Workspace Boundaries."""

from __future__ import annotations
import os
import shutil
from typing import Dict, List, Any, Optional
from pathlib import Path


class FileSystemTool:
    """Provides secure file system operations (create, read, modify, delete, search) restricted to a root directory."""

    def __init__(self, root_dir: str) -> None:
        self.root_dir = Path(root_dir).resolve()
        self.root_dir.mkdir(parents=True, exist_ok=True)

    def _resolve_path(self, relative_path: str) -> Path:
        resolved = (self.root_dir / relative_path).resolve()
        if not str(resolved).startswith(str(self.root_dir)):
            raise PermissionError(f"Access denied: path '{relative_path}' escapes workspace root.")
        return resolved

    def create_file(self, relative_path: str, content: str = "") -> str:
        target = self._resolve_path(relative_path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        return str(target)

    def read_file(self, relative_path: str) -> str:
        target = self._resolve_path(relative_path)
        if not target.exists():
            raise FileNotFoundError(f"File '{relative_path}' does not exist.")
        return target.read_text(encoding="utf-8")

    def modify_file(self, relative_path: str, new_content: str) -> str:
        target = self._resolve_path(relative_path)
        if not target.exists():
            raise FileNotFoundError(f"File '{relative_path}' does not exist.")
        target.write_text(new_content, encoding="utf-8")
        return str(target)

    def delete_file(self, relative_path: str) -> bool:
        target = self._resolve_path(relative_path)
        if target.exists():
            if target.is_dir():
                shutil.rmtree(target)
            else:
                target.unlink()
            return True
        return False

    def search_files(self, pattern: str = "*") -> List[str]:
        results: List[str] = []
        for p in self.root_dir.glob(f"**/{pattern}"):
            if p.is_file():
                rel = p.relative_to(self.root_dir)
                results.append(str(rel).replace("\\", "/"))
        return results
