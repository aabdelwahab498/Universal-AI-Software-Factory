"""
Partial Regenerator (v0.19.0)
Selective partial file regenerator regenerating ONLY affected source files without touching unaffected code.
"""

from typing import Dict, Any, List, Optional


class PartialRegenerator:
    """
    Regenerates only affected files during incremental updates.
    """

    def regenerate_affected_files(self, affected_paths: List[str], full_manifest: Dict[str, str]) -> Dict[str, str]:
        """Regenerates only the files specified in affected_paths."""
        regenerated = {}
        for path in affected_paths:
            if path in full_manifest:
                regenerated[path] = full_manifest[path] + "\n# Incremental update applied\n"
        return regenerated
