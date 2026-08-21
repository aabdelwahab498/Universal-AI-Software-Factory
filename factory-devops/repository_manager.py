"""
Repository Manager (v0.16.0)
Monorepo and polyrepo project repository manager tracking project structures, layout metadata,
and repository configuration settings.
"""

from pathlib import Path
from typing import Dict, Any, List, Optional
import time


class RepositoryManager:
    """
    Manages project repository configurations and layout topology.
    """

    def __init__(self, workspace_root: Optional[Path] = None):
        self.workspace_root: Path = workspace_root or Path(__file__).resolve().parent.parent
        self.repositories: Dict[str, Dict[str, Any]] = {}

    def register_repository(
        self,
        repo_name: str,
        repo_type: str = "monorepo",
        default_branch: str = "main",
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Registers a project repository configuration."""
        repo_record = {
            "name": repo_name,
            "type": repo_type,
            "default_branch": default_branch,
            "path": str(self.workspace_root / "projects" / repo_name),
            "metadata": metadata or {},
            "created_at": time.time()
        }
        self.repositories[repo_name] = repo_record
        return repo_record

    def get_repository(self, repo_name: str) -> Optional[Dict[str, Any]]:
        """Retrieves repository record by name."""
        return self.repositories.get(repo_name)

    def list_repositories(self) -> List[Dict[str, Any]]:
        """Lists all registered repositories."""
        return list(self.repositories.values())
