"""
Deployment Config Manager (v0.18.0)
Helm values specifications and Kustomize overlays configuration manager.
"""

from typing import Dict, Any, List, Optional


class DeploymentConfigManager:
    """
    Manages Helm values files and Kustomize environment overlays.
    """

    def generate_helm_values(self, app_name: str, replica_count: int = 3) -> Dict[str, Any]:
        """Generates Helm values configuration dictionary."""
        return {
            "appName": app_name,
            "replicaCount": replica_count,
            "image": {"repository": f"factory/{app_name}", "tag": "latest", "pullPolicy": "IfNotPresent"},
            "ingress": {"enabled": True, "hosts": [{"host": f"{app_name}.factory.io"}]}
        }
