"""
Production Engine (v0.18.0)
Master Coordinator Facade for the Production-Ready Enterprise Cloud Platform v0.18.0.
Unifies Cloud Native Runtime, Enterprise Observability, Reliability Engine, Configuration Management,
AIOps Center, and Enterprise Admin Center.
Communicates through existing ControlEngine, SaaSEngine, WorkspaceAPI, DevOpsEngine, SecurityEngine and EventBus.
"""

from typing import Dict, Any, List, Optional
from pathlib import Path
import sys

# Ensure imports resolve cleanly in standalone and package mode
prod_dir = Path(__file__).resolve().parent
if str(prod_dir) not in sys.path:
    sys.path.insert(0, str(prod_dir))

try:
    from .cloud_runtime.runtime_cluster_manager import RuntimeClusterManager
    from .cloud_runtime.service_mesh_manager import ServiceMeshManager
    from .cloud_runtime.workload_scheduler import WorkloadScheduler
    from .cloud_runtime.resource_manager import ResourceManager
    from .cloud_runtime.autoscaling_engine import AutoscalingEngine
    from .cloud_runtime.node_manager import NodeManager
    from .cloud_runtime.container_orchestrator import ContainerOrchestrator
    from .cloud_runtime.runtime_health_manager import RuntimeHealthManager

    from .observability.distributed_tracing import DistributedTracing
    from .observability.log_aggregation import LogAggregation
    from .observability.metrics_engine import MetricsEngine
    from .observability.alert_manager import AlertManager
    from .observability.dashboard_builder import DashboardBuilder
    from .observability.anomaly_detector import AnomalyDetector
    from .observability.sla_monitor import SLAMonitor

    from .reliability.chaos_engineering import ChaosEngineering
    from .reliability.failure_simulator import FailureSimulator
    from .reliability.self_healing_engine import SelfHealingEngine
    from .reliability.disaster_recovery_manager import DisasterRecoveryManager
    from .reliability.backup_orchestrator import BackupOrchestrator
    from .reliability.availability_manager import AvailabilityManager

    from .configuration.config_registry import ConfigRegistry
    from .configuration.environment_manager import EnvironmentManager
    from .configuration.feature_flag_manager import FeatureFlagManager
    from .configuration.secret_rotation import SecretRotationManager
    from .configuration.deployment_config_manager import DeploymentConfigManager

    from .aiops.incident_predictor import IncidentPredictor
    from .aiops.root_cause_ai import RootCauseAI
    from .aiops.performance_predictor import PerformancePredictor
    from .aiops.capacity_predictor import CapacityPredictor
    from .aiops.optimization_advisor import OptimizationAdvisor

    from .admin.system_dashboard import SystemDashboard
    from .admin.tenant_operations import TenantOperations
    from .admin.runtime_control_panel import RuntimeControlPanel
    from .admin.security_operations_center import SecurityOperationsCenter
    from .admin.cost_control_center import CostControlCenter
    from .admin.compliance_center import ComplianceCenter
except ImportError:
    from cloud_runtime.runtime_cluster_manager import RuntimeClusterManager
    from cloud_runtime.service_mesh_manager import ServiceMeshManager
    from cloud_runtime.workload_scheduler import WorkloadScheduler
    from cloud_runtime.resource_manager import ResourceManager
    from cloud_runtime.autoscaling_engine import AutoscalingEngine
    from cloud_runtime.node_manager import NodeManager
    from cloud_runtime.container_orchestrator import ContainerOrchestrator
    from cloud_runtime.runtime_health_manager import RuntimeHealthManager

    from observability.distributed_tracing import DistributedTracing
    from observability.log_aggregation import LogAggregation
    from observability.metrics_engine import MetricsEngine
    from observability.alert_manager import AlertManager
    from observability.dashboard_builder import DashboardBuilder
    from observability.anomaly_detector import AnomalyDetector
    from observability.sla_monitor import SLAMonitor

    from reliability.chaos_engineering import ChaosEngineering
    from reliability.failure_simulator import FailureSimulator
    from reliability.self_healing_engine import SelfHealingEngine
    from reliability.disaster_recovery_manager import DisasterRecoveryManager
    from reliability.backup_orchestrator import BackupOrchestrator
    from reliability.availability_manager import AvailabilityManager

    from configuration.config_registry import ConfigRegistry
    from configuration.environment_manager import EnvironmentManager
    from configuration.feature_flag_manager import FeatureFlagManager
    from configuration.secret_rotation import SecretRotationManager
    from configuration.deployment_config_manager import DeploymentConfigManager

    from aiops.incident_predictor import IncidentPredictor
    from aiops.root_cause_ai import RootCauseAI
    from aiops.performance_predictor import PerformancePredictor
    from aiops.capacity_predictor import CapacityPredictor
    from aiops.optimization_advisor import OptimizationAdvisor

    from admin.system_dashboard import SystemDashboard
    from admin.tenant_operations import TenantOperations
    from admin.runtime_control_panel import RuntimeControlPanel
    from admin.security_operations_center import SecurityOperationsCenter
    from admin.cost_control_center import CostControlCenter
    from admin.compliance_center import ComplianceCenter


class ProductionEngine:
    """
    Master Facade for Enterprise Cloud Production Platform (v0.18.0).
    Orchestrates Kubernetes cloud runtime, observability, reliability, configuration, AIOps, and enterprise administration.
    """

    def __init__(self):
        # 1. Cloud Native Runtime
        self.cluster_manager = RuntimeClusterManager()
        self.service_mesh = ServiceMeshManager()
        self.workload_scheduler = WorkloadScheduler()
        self.resource_manager = ResourceManager()
        self.autoscaling = AutoscalingEngine()
        self.node_manager = NodeManager()
        self.container_orchestrator = ContainerOrchestrator()
        self.health_manager = RuntimeHealthManager()

        # 2. Enterprise Observability
        self.tracing = DistributedTracing()
        self.log_aggregation = LogAggregation()
        self.metrics_engine = MetricsEngine()
        self.alert_manager = AlertManager()
        self.dashboard_builder = DashboardBuilder()
        self.anomaly_detector = AnomalyDetector()
        self.sla_monitor = SLAMonitor()

        # 3. Production Reliability
        self.chaos_engineering = ChaosEngineering()
        self.failure_simulator = FailureSimulator()
        self.self_healing = SelfHealingEngine()
        self.disaster_recovery = DisasterRecoveryManager()
        self.backup_orchestrator = BackupOrchestrator()
        self.availability_manager = AvailabilityManager()

        # 4. Enterprise Configuration
        self.config_registry = ConfigRegistry()
        self.environment_manager = EnvironmentManager()
        self.feature_flags = FeatureFlagManager()
        self.secret_rotation = SecretRotationManager()
        self.deployment_config = DeploymentConfigManager()

        # 5. AIOps Center
        self.incident_predictor = IncidentPredictor()
        self.root_cause_ai = RootCauseAI()
        self.performance_predictor = PerformancePredictor()
        self.capacity_predictor = CapacityPredictor()
        self.optimization_advisor = OptimizationAdvisor()

        # 6. Enterprise Admin Center
        self.system_dashboard = SystemDashboard()
        self.tenant_operations = TenantOperations()
        self.runtime_control_panel = RuntimeControlPanel()
        self.security_operations_center = SecurityOperationsCenter()
        self.cost_control_center = CostControlCenter()
        self.compliance_center = ComplianceCenter()

    def get_platform_health_overview(self) -> Dict[str, Any]:
        """Returns consolidated platform operational health and compliance status."""
        return {
            "vitals": self.system_dashboard.get_system_vitals(),
            "slo_status": self.sla_monitor.get_slo_status(),
            "ha_posture": self.availability_manager.verify_ha_posture(),
            "security_posture": self.security_operations_center.get_security_posture(),
            "finops_summary": self.cost_control_center.get_cloud_cost_summary(),
            "compliance_status": self.compliance_center.get_compliance_status(),
            "status": "PRODUCTION_READY"
        }
