# factory-runtime/hardening/repo_analyzer.py
"""Repository Intelligence & Topology Analyzer - Inspects Existing Codebases."""

from __future__ import annotations
import os
import json
from typing import Dict, List, Any, Optional, Set
from pathlib import Path
from dataclasses import dataclass, field


@dataclass
class RepositoryAnalysisReport:
    repo_path: str
    detected_languages: List[str]
    detected_frameworks: List[str]
    dependencies: List[str]
    file_count: int
    directory_structure: Dict[str, Any]
    architecture_pattern: str
    technical_debt_items: List[str]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "repo_path": self.repo_path,
            "detected_languages": self.detected_languages,
            "detected_frameworks": self.detected_frameworks,
            "dependencies_count": len(self.dependencies),
            "file_count": self.file_count,
            "directory_structure": self.directory_structure,
            "architecture_pattern": self.architecture_pattern,
            "technical_debt_items": self.technical_debt_items
        }


class RepositoryAnalyzer:
    """Inspects existing project directories to build structural topology maps and identify technical debt."""

    def __init__(self, repo_path: str) -> None:
        self.repo_path = Path(repo_path).resolve()

    def analyze_repository(self) -> RepositoryAnalysisReport:
        if not self.repo_path.exists():
            raise FileNotFoundError(f"Repository path '{self.repo_path}' does not exist.")

        languages: Set[str] = set()
        frameworks: Set[str] = set()
        dependencies: Set[str] = set()
        debt_items: List[str] = []
        file_count = 0
        dir_struct: Dict[str, Any] = {"dirs": [], "files": []}

        for root, dirs, files in os.walk(self.repo_path):
            # Skip hidden and cache dirs
            dirs[:] = [d for d in dirs if not d.startswith(".") and d not in ("__pycache__", "node_modules", "venv")]
            rel_dir = os.path.relpath(root, self.repo_path)
            if rel_dir != ".":
                dir_struct["dirs"].append(rel_dir.replace("\\", "/"))

            for f in files:
                file_count += 1
                rel_file = os.path.join(rel_dir, f).replace("\\", "/") if rel_dir != "." else f
                dir_struct["files"].append(rel_file)

                # Language detection
                if f.endswith(".py"):
                    languages.add("Python")
                elif f.endswith(".tsx") or f.endswith(".ts"):
                    languages.add("TypeScript")
                elif f.endswith(".jsx") or f.endswith(".js"):
                    languages.add("JavaScript")
                elif f.endswith(".html") or f.endswith(".css"):
                    languages.add("HTML/CSS")

                # Dependency inspection
                full_fpath = Path(root) / f
                if f in ("requirements.txt", "pyproject.toml"):
                    try:
                        text = full_fpath.read_text(encoding="utf-8")
                        for line in text.splitlines():
                            line_str = line.strip()
                            if line_str and not line_str.startswith("#"):
                                pkg = line_str.split("==")[0].split(">=")[0].strip()
                                dependencies.add(pkg)
                                if pkg.lower() in ("fastapi", "flask", "django"):
                                    frameworks.add(pkg.capitalize())
                    except Exception:
                        pass
                elif f == "package.json":
                    try:
                        pkg_json = json.loads(full_fpath.read_text(encoding="utf-8"))
                        deps = {**pkg_json.get("dependencies", {}), **pkg_json.get("devDependencies", {})}
                        for dep_name in deps.keys():
                            dependencies.add(dep_name)
                            if dep_name in ("react", "express", "next", "vue"):
                                frameworks.add(dep_name.capitalize())
                    except Exception:
                        pass

        # Technical debt inspection
        has_tests = any("test" in f.lower() for f in dir_struct["files"])
        if not has_tests:
            debt_items.append("Missing test suite (no test files detected).")
        if not (self.repo_path / "README.md").exists():
            debt_items.append("Missing documentation (no README.md detected).")

        arch_pattern = "Clean Architecture" if "src" in dir_struct["dirs"] else "Monolithic Layout"

        return RepositoryAnalysisReport(
            repo_path=str(self.repo_path),
            detected_languages=list(languages),
            detected_frameworks=list(frameworks),
            dependencies=list(dependencies),
            file_count=file_count,
            directory_structure=dir_struct,
            architecture_pattern=arch_pattern,
            technical_debt_items=debt_items
        )
