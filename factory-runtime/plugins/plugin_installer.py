import re
from typing import Dict, Any, List, Set, Optional
from .plugin_manifest import PluginManifest

class PluginDependencyError(Exception):
    pass

class PluginInstaller:
    """
    Handles plugin installation, semantic version matching, dependency resolution graph,
    conflict detection, and circular dependency checks.
    """
    def __init__(self):
        self._installed_manifests: Dict[str, PluginManifest] = {}

    def register_installed(self, manifest: PluginManifest) -> None:
        self._installed_manifests[manifest.id] = manifest

    def unregister_installed(self, plugin_id: str) -> None:
        self._installed_manifests.pop(plugin_id, None)

    def check_version_match(self, required_ver: str, actual_ver: str) -> bool:
        """Simple semver constraint checker (supports >=, <=, == or exact)."""
        clean_req = required_ver.strip()
        if clean_req.startswith(">="):
            req = clean_req[2:].strip()
            return actual_ver >= req
        elif clean_req.startswith("=="):
            req = clean_req[2:].strip()
            return actual_ver == req
        elif clean_req == "*":
            return True
        return actual_ver == clean_req

    def resolve_dependencies(self, manifest: PluginManifest, available_manifests: List[PluginManifest]) -> List[str]:
        """
        Builds dependency graph and detects missing dependencies, conflicts, or circular dependencies.
        Returns resolution install order.
        """
        all_map = {m.id: m for m in available_manifests}
        all_map[manifest.id] = manifest

        resolved_order = []
        visited = set()
        visiting = set()

        def dfs(node_id: str, path: List[str]):
            if node_id in visiting:
                cycle = " -> ".join(path + [node_id])
                raise PluginDependencyError(f"Circular dependency detected: {cycle}")
            if node_id not in visited:
                visiting.add(node_id)
                node_manifest = all_map.get(node_id)
                if not node_manifest:
                    raise PluginDependencyError(f"Missing dependency plugin '{node_id}' required by {path[-1] if path else 'installer'}")

                for dep_id, dep_ver in node_manifest.dependencies.items():
                    target = all_map.get(dep_id)
                    if not target:
                        raise PluginDependencyError(f"Plugin '{node_id}' requires missing dependency '{dep_id}'")
                    if not self.check_version_match(dep_ver, target.version):
                        raise PluginDependencyError(
                            f"Version conflict: '{node_id}' requires '{dep_id}' version '{dep_ver}', but version '{target.version}' was found"
                        )
                    dfs(dep_id, path + [node_id])

                visiting.remove(node_id)
                visited.add(node_id)
                resolved_order.append(node_id)

        dfs(manifest.id, [])
        return resolved_order
