"""
Project Explorer (v0.14.0)
Intelligent workspace tree explorer supporting projects, specifications, agents,
plugins, providers, workflows, documentation, artifacts, knowledge index, and snapshots.
"""

from pathlib import Path
from typing import Dict, Any, List, Optional, Set


class ProjectExplorer:
    """
    Intelligent Explorer tree model with category filtering, search, bookmarks, and favorites.
    """

    CATEGORIES = [
        "Folders",
        "Projects",
        "Specifications",
        "Agents",
        "Plugins",
        "Providers",
        "Workflows",
        "Documentation",
        "Generated Artifacts",
        "Knowledge Index",
        "Snapshots"
    ]

    def __init__(self, workspace_root: Optional[Path] = None):
        self.workspace_root: Path = workspace_root or Path(__file__).resolve().parent.parent
        self.bookmarks: Set[str] = set()
        self.favorites: Set[str] = set()
        self.node_index: List[Dict[str, Any]] = []

    def scan_workspace(self, root_path: Optional[Path] = None) -> Dict[str, List[Dict[str, Any]]]:
        """
        Scans workspace directory tree and categorizes node items.
        """
        scan_root = root_path or self.workspace_root
        categorized: Dict[str, List[Dict[str, Any]]] = {cat: [] for cat in self.CATEGORIES}
        self.node_index.clear()

        if not scan_root.exists():
            return categorized

        # Discover top-level and relevant sub-entities
        for path in scan_root.rglob("*"):
            if any(part.startswith(".") and part not in [".github", ".factory_snapshots"] for part in path.parts):
                continue
            if "__pycache__" in path.parts:
                continue

            rel_path = str(path.relative_to(scan_root))
            category = self._determine_category(path, rel_path)

            node = {
                "name": path.name,
                "path": rel_path,
                "absolute_path": str(path),
                "is_dir": path.is_dir(),
                "category": category,
                "bookmarked": rel_path in self.bookmarks,
                "favorite": rel_path in self.favorites
            }

            if category in categorized:
                categorized[category].append(node)
            self.node_index.append(node)

        return categorized

    def search_nodes(self, query: str, category: Optional[str] = None) -> List[Dict[str, Any]]:
        """Searches indexed workspace nodes matching query string and optional category filter."""
        query_lower = query.lower()
        results = []
        for node in self.node_index:
            if category and node["category"] != category:
                continue
            if query_lower in node["name"].lower() or query_lower in node["path"].lower():
                results.append(node)
        return results

    def filter_nodes(self, category: str) -> List[Dict[str, Any]]:
        """Filters nodes by category."""
        return [node for node in self.node_index if node["category"] == category]

    def add_bookmark(self, rel_path: str):
        """Adds a path to bookmarks."""
        self.bookmarks.add(rel_path)
        for node in self.node_index:
            if node["path"] == rel_path:
                node["bookmarked"] = True

    def remove_bookmark(self, rel_path: str):
        """Removes a path from bookmarks."""
        self.bookmarks.discard(rel_path)
        for node in self.node_index:
            if node["path"] == rel_path:
                node["bookmarked"] = False

    def get_bookmarks(self) -> List[str]:
        """Returns list of bookmarked paths."""
        return sorted(list(self.bookmarks))

    def add_favorite(self, rel_path: str):
        """Adds a path to favorites."""
        self.favorites.add(rel_path)
        for node in self.node_index:
            if node["path"] == rel_path:
                node["favorite"] = True

    def remove_favorite(self, rel_path: str):
        """Removes a path from favorites."""
        self.favorites.discard(rel_path)
        for node in self.node_index:
            if node["path"] == rel_path:
                node["favorite"] = False

    def get_favorites(self) -> List[str]:
        """Returns list of favorite paths."""
        return sorted(list(self.favorites))

    def _determine_category(self, path: Path, rel_path: str) -> str:
        """Determines item category based on path conventions."""
        rel_lower = rel_path.lower()

        if ".factory_snapshots" in rel_lower or "snapshot" in rel_lower:
            return "Snapshots"
        elif "knowledge" in rel_lower or ".knowledge_cache" in rel_lower:
            return "Knowledge Index"
        elif "projects" in rel_lower or "project_" in rel_lower:
            return "Projects"
        elif "spec" in rel_lower or "requirement" in rel_lower:
            return "Specifications"
        elif "agent" in rel_lower:
            return "Agents"
        elif "plugin" in rel_lower:
            return "Plugins"
        elif "provider" in rel_lower:
            return "Providers"
        elif "workflow" in rel_lower or "dag" in rel_lower or "orchestrator" in rel_lower:
            return "Workflows"
        elif "doc" in rel_lower or rel_lower.endswith(".md"):
            return "Documentation"
        elif "artifact" in rel_lower or "build" in rel_lower:
            return "Generated Artifacts"
        else:
            return "Folders" if path.is_dir() else "Documentation"
