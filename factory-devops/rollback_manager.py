"""
Rollback Manager (v0.16.0)
Automated and manual rollback engine restoring environments to previous healthy release states.
"""

import time
from typing import Dict, Any, List, Optional
try:
    from .environment_manager import DeploymentEnvironment
except ImportError:
    from environment_manager import DeploymentEnvironment


class RollbackManager:
    """
    Rollback coordinator reversing failed deployments.
    """

    def __init__(self):
        self.rollback_history: List[Dict[str, Any]] = []

    def trigger_rollback(
        self,
        app_name: str,
        environment: DeploymentEnvironment,
        target_version: str,
        reason: str = "Deployment verification failure"
    ) -> Dict[str, Any]:
        """Triggers a rollback to a specified target version."""
        record = {
            "app_name": app_name,
            "environment": environment.value,
            "target_version": target_version,
            "reason": reason,
            "status": "ROLLED_BACK",
            "timestamp": time.time()
        }
        self.rollback_history.append(record)
        return record
