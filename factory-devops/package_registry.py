"""
Package Registry (v0.16.0)
OCI/Docker container image and package registry abstraction (npm, PyPI, OCI images).
"""

from typing import Dict, Any, List, Optional


class PackageRegistry:
    """
    Registry for container images and package releases.
    """

    def __init__(self):
        self.packages: Dict[str, Dict[str, Any]] = {}

    def push_package(self, package_name: str, tag: str, package_type: str = "docker") -> Dict[str, Any]:
        """Pushes a container image or package to the registry."""
        key = f"{package_name}:{tag}"
        record = {
            "name": package_name,
            "tag": tag,
            "type": package_type,
            "status": "PUSHED"
        }
        self.packages[key] = record
        return record

    def list_tags(self, package_name: str) -> List[str]:
        """Lists tags registered for a package."""
        return [pkg["tag"] for pkg in self.packages.values() if pkg["name"] == package_name]
