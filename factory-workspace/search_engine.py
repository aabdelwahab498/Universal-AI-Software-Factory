"""
Workspace Search Engine (v0.14.0)
Unified search engine querying across workspace files, specifications, documentation,
knowledge index, agents, and logs.
"""

from pathlib import Path
from typing import Dict, Any, List, Optional


class WorkspaceSearchEngine:
    """
    Intelligent Search Engine indexing and matching entities across the workspace.
    """

    TARGET_TYPES = ["files", "specifications", "documentation", "knowledge_index", "agents", "logs"]

    def __init__(self, workspace_root: Optional[Path] = None):
        self.workspace_root: Path = workspace_root or Path(__file__).resolve().parent.parent
        self.index: List[Dict[str, Any]] = []

    def index_workspace(self, root_path: Optional[Path] = None):
        """Indexes files and metadata from the workspace root."""
        target_root = root_path or self.workspace_root
        self.index.clear()

        if not target_root.exists():
            return

        for path in target_root.rglob("*"):
            if path.is_file() and not any(part.startswith(".") and part not in [".github"] for part in path.parts):
                rel_path = str(path.relative_to(target_root))
                target_type = self._determine_target_type(rel_path)

                self.index.append({
                    "name": path.name,
                    "path": rel_path,
                    "absolute_path": str(path),
                    "target_type": target_type,
                    "size_bytes": path.stat().st_size if path.exists() else 0
                })

    def search(self, query: str, target_types: Optional[List[str]] = None) -> List[Dict[str, Any]]:
        """
        Executes unified search query against indexed items.
        """
        if not self.index:
            self.index_workspace()

        query_lower = query.lower()
        results = []
        for item in self.index:
            if target_types and item["target_type"] not in target_types:
                continue
            if query_lower in item["name"].lower() or query_lower in item["path"].lower():
                results.append(item)
        return results

    def _determine_target_type(self, rel_path: str) -> str:
        """Helper to map path to search target type."""
        rel_lower = rel_path.lower()
        if "spec" in rel_lower or "requirement" in rel_lower:
            return "specifications"
        elif rel_lower.endswith(".md") or "doc" in rel_lower:
            return "documentation"
        elif "knowledge" in rel_lower:
            return "knowledge_index"
        elif "agent" in rel_lower:
            return "agents"
        elif "log" in rel_lower:
            return "logs"
        return "files"
