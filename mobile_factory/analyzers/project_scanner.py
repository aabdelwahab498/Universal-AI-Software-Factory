"""
ProjectScanner & Structure Analyzer Component (v1.0.0)
Performs low-level recursive file/folder scanning, collecting file counts, line statistics, and layout summaries.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Any, List, Optional
from mobile_factory.analyzers.file_classifier import FileClassifier, FileCategory


@dataclass
class ScanStatistics:
    """Summary metrics of project file counts, size, and category distribution."""

    total_files: int = 0
    total_directories: int = 0
    total_size_bytes: int = 0
    total_dart_lines: int = 0
    category_counts: Dict[str, int] = field(default_factory=dict)
    file_list: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        """Serializes statistics to dictionary."""
        return {
            "total_files": self.total_files,
            "total_directories": self.total_directories,
            "total_size_bytes": self.total_size_bytes,
            "total_dart_lines": self.total_dart_lines,
            "category_counts": self.category_counts,
            "file_list_count": len(self.file_list)
        }


class ProjectScanner:
    """Low-level file scanner calculating statistics and category distribution."""

    def __init__(self, classifier: Optional[FileClassifier] = None) -> None:
        self.classifier = classifier or FileClassifier()

    def scan_directory(self, root_path: Path) -> ScanStatistics:
        """Recursively scans root_path and accumulates file statistics."""
        stats = ScanStatistics()
        if not root_path.exists():
            return stats

        for path in root_path.rglob("*"):
            # Skip hidden VCS and build cache folders
            parts = list(path.parts)
            if any(p.startswith(".") or p in ["build", ".dart_tool", "node_modules"] for p in parts):
                continue

            rel_path = path.relative_to(root_path)
            rel_str = str(rel_path)

            if path.is_dir():
                stats.total_directories += 1
            elif path.is_file():
                stats.total_files += 1
                stats.file_list.append(rel_str)

                try:
                    file_size = path.stat().st_size
                    stats.total_size_bytes += file_size
                except OSError:
                    file_size = 0

                cat = self.classifier.classify_file(rel_path)
                cat_name = cat.value
                stats.category_counts[cat_name] = stats.category_counts.get(cat_name, 0) + 1

                # Count lines in Dart files
                if cat in [FileCategory.SOURCE_DART, FileCategory.TEST_DART]:
                    try:
                        with open(path, "r", encoding="utf-8", errors="ignore") as f:
                            lines = sum(1 for _ in f)
                            stats.total_dart_lines += lines
                    except Exception:
                        pass

        return stats


class ProjectStructureAnalyzer:
    """Structure analyzer analyzing file distribution metrics for technical health evaluation."""

    def analyze_structure(self, stats: ScanStatistics) -> Dict[str, Any]:
        """Evaluates overall structural metrics from ScanStatistics."""
        source_count = stats.category_counts.get(FileCategory.SOURCE_DART.value, 0)
        test_count = stats.category_counts.get(FileCategory.TEST_DART.value, 0)
        ratio = (test_count / source_count) if source_count > 0 else 0.0

        return {
            "source_files": source_count,
            "test_files": test_count,
            "test_to_source_ratio": round(ratio, 2),
            "dart_lines_of_code": stats.total_dart_lines,
            "has_tests": test_count > 0
        }
