"""
Impact Generator (v0.19.0)
Downstream impact analysis engine determining which code files are affected by requirement changes.
"""

from typing import Dict, Any, List, Optional


class ImpactGenerator:
    """
    Analyzes downstream code impact of requirement modifications.
    """

    def analyze_impact(self, modified_features: List[str]) -> List[str]:
        """Returns list of affected relative file paths."""
        affected_files = []
        for feat in modified_features:
            affected_files.append(f"src/controllers/{feat}_controller.py")
            affected_files.append(f"src/services/{feat}_service.py")
        return affected_files
