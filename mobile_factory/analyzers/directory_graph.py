"""
DirectoryGraphBuilder Component (v1.0.0)
Builds topological directory structure maps and file tree graphs for mobile projects.
"""

from __future__ import annotations
from pathlib import Path
from typing import Dict, Any, List, Optional
from mobile_factory.analyzers.file_classifier import FileClassifier, FileCategory


class DirectoryGraphBuilder:
    """Builder component producing topological tree representations of target directories."""

    def __init__(self, classifier: Optional[FileClassifier] = None) -> None:
        self.classifier = classifier or FileClassifier()

    def build_graph(self, root_path: Path, max_depth: int = 5) -> Dict[str, Any]:
        """Traverses root_path recursively to build directory hierarchy graph."""
        if not root_path.exists():
            return {}

        return self._traverse_directory(root_path, root_path, depth=0, max_depth=max_depth)

    def _traverse_directory(
        self,
        current_dir: Path,
        root_path: Path,
        depth: int,
        max_depth: int
    ) -> Dict[str, Any]:
        """Internal recursive directory traversal helper."""
        if depth > max_depth:
            return {"type": "directory", "name": current_dir.name, "truncated": True}

        node: Dict[str, Any] = {
            "type": "directory",
            "name": current_dir.name,
            "relative_path": str(current_dir.relative_to(root_path)),
            "children": []
        }

        try:
            entries = sorted(list(current_dir.iterdir()), key=lambda p: (not p.is_dir(), p.name.lower()))
            for entry in entries:
                # Ignore hidden VCS and cache directories
                if entry.name.startswith(".") or entry.name in ["build", ".dart_tool", "node_modules"]:
                    continue

                if entry.is_dir():
                    child_node = self._traverse_directory(entry, root_path, depth + 1, max_depth)
                    node["children"].append(child_node)
                else:
                    rel_path = entry.relative_to(root_path)
                    category = self.classifier.classify_file(rel_path)
                    node["children"].append({
                        "type": "file",
                        "name": entry.name,
                        "relative_path": str(rel_path),
                        "category": category.value,
                        "size_bytes": entry.stat().st_size if entry.exists() else 0
                    })
        except PermissionError:
            node["error"] = "Permission Denied"

        return node
