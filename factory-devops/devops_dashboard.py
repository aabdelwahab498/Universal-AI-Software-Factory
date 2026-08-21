"""
DevOps Dashboard (v0.16.0)
Telemetry visualizer presenting SDLC status, active CI/CD pipelines, environment map,
SLA metrics, and open incidents.
"""

from typing import Dict, Any, List, Optional
try:
    from .pipeline_executor import PipelineExecutor
    from .deployment_manager import DeploymentManager
    from .sla_manager import SLAManager
    from .incident_manager import IncidentManager
except ImportError:
    from pipeline_executor import PipelineExecutor
    from deployment_manager import DeploymentManager
    from sla_manager import SLAManager
    from incident_manager import IncidentManager


class DevOpsDashboard:
    """
    Dashboard providing unified visibility over SDLC operations and production health.
    """

    def __init__(
        self,
        pipeline_executor: Optional[PipelineExecutor] = None,
        deployment_manager: Optional[DeploymentManager] = None,
        sla_manager: Optional[SLAManager] = None,
        incident_manager: Optional[IncidentManager] = None
    ):
        self.pipeline_executor: PipelineExecutor = pipeline_executor or PipelineExecutor()
        self.deployment_manager: DeploymentManager = deployment_manager or DeploymentManager()
        self.sla_manager: SLAManager = sla_manager or SLAManager()
        self.incident_manager: IncidentManager = incident_manager or IncidentManager()

    def get_sdlc_overview(self) -> Dict[str, Any]:
        """Returns overall SDLC health and pipeline metrics."""
        return {
            "active_pipelines_count": len(self.pipeline_executor.execution_history),
            "total_deployments_count": len(self.deployment_manager.deployment_history),
            "availability_pct": self.sla_manager.calculate_availability(),
            "open_incidents_count": len(self.incident_manager.incidents),
            "status": "HEALTHY"
        }

    def get_environment_map(self) -> Dict[str, Any]:
        """Returns environments status map."""
        return {
            "DEV": "ACTIVE",
            "QA": "ACTIVE",
            "STAGING": "ACTIVE",
            "PRODUCTION": "ACTIVE"
        }
