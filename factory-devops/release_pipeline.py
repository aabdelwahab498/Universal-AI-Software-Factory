"""
Release Pipeline (v0.16.0)
Automated release management, semantic versioning tag generation, and release notes builder.
"""

import time
from typing import Dict, Any, List, Optional


class ReleasePipeline:
    """
    Manages semantic version releases and release notes creation.
    """

    def __init__(self):
        self.releases: List[Dict[str, Any]] = []

    def create_release(
        self,
        project_name: str,
        version: str,
        notes: str,
        artifacts: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """Creates a new official software release."""
        record = {
            "project_name": project_name,
            "version": version,
            "notes": notes,
            "artifacts": artifacts or [],
            "status": "RELEASED",
            "timestamp": time.time()
        }
        self.releases.append(record)
        return record

    def get_latest_release(self, project_name: str) -> Optional[Dict[str, Any]]:
        """Returns the most recent release record for a project."""
        project_releases = [r for r in self.releases if r["project_name"] == project_name]
        return project_releases[-1] if project_releases else None
