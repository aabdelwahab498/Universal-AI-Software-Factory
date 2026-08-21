"""
Generation Metrics (v0.19.0)
Telemetry collector tracking generated lines of code, test coverage, and generation speed.
"""

from typing import Dict, Any, List, Optional


class GenerationMetrics:
    """
    Collects code generation volume and quality metrics.
    """

    def __init__(self):
        self.total_loc: int = 0
        self.total_files: int = 0
        self.generated_tests_count: int = 0

    def record_file_generation(self, file_path: str, content: str):
        """Records file generation statistics."""
        loc = len(content.splitlines())
        self.total_loc += loc
        self.total_files += 1
        if "test" in file_path.lower():
            self.generated_tests_count += 1

    def get_metrics_summary(self) -> Dict[str, Any]:
        """Returns generation metrics summary."""
        return {
            "total_files": self.total_files,
            "total_loc": self.total_loc,
            "generated_tests_count": self.generated_tests_count
        }
