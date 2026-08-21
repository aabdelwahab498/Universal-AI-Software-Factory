"""
Environment Manager (v0.16.0)
DevOps deployment environment manager configuring Dev, QA, Staging, and Production profiles.
"""

from enum import Enum
from typing import Dict, Any, List, Optional


class DeploymentEnvironment(str, Enum):
    DEV = "DEV"
    QA = "QA"
    STAGING = "STAGING"
    PRODUCTION = "PRODUCTION"


class DevOpsEnvironmentManager:
    """
    Manages environment profiles and configuration parameters across environments.
    """

    def __init__(self):
        self.environments: Dict[str, Dict[str, Any]] = {
            DeploymentEnvironment.DEV.value: {"name": "Development", "auto_deploy": True, "variables": {}},
            DeploymentEnvironment.QA.value: {"name": "Quality Assurance", "auto_deploy": True, "variables": {}},
            DeploymentEnvironment.STAGING.value: {"name": "Staging", "auto_deploy": True, "variables": {}},
            DeploymentEnvironment.PRODUCTION.value: {"name": "Production", "auto_deploy": False, "variables": {}}
        }

    def get_environment_config(self, env: DeploymentEnvironment) -> Dict[str, Any]:
        """Retrieves environment profile configuration."""
        return self.environments.get(env.value, {})

    def set_environment_variable(self, env: DeploymentEnvironment, key: str, value: str):
        """Sets an environment variable for a target environment."""
        if env.value in self.environments:
            self.environments[env.value]["variables"][key] = value
