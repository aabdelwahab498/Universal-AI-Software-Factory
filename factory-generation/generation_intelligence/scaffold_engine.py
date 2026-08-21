"""
Scaffold Engine (v0.19.0)
Scaffolds directory tree structures and boilerplate repository files.
"""

from typing import Dict, Any, List, Optional
from pathlib import Path


class ScaffoldEngine:
    """
    Scaffolds project file trees on disk.
    """

    def scaffold_repository_tree(self, root_path: Path, manifest: Dict[str, str]) -> List[str]:
        """Writes generated files to target root directory."""
        created_paths: List[str] = []
        for rel_path, content in manifest.items():
            full_path = root_path / rel_path
            full_path.parent.mkdir(parents=True, exist_ok=True)
            full_path.write_text(content, encoding="utf-8")
            created_paths.append(str(full_path))
        return created_paths
