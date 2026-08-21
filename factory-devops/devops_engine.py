"""
DevOps Engine (v0.16.0)
Master Engine Facade for the Enterprise DevOps & Delivery Platform v0.16.0.
Coordinates repository management, Git branching, AI code reviews, CI/CD pipelines, Docker,
Kubernetes, Terraform IaC, multi-cloud deployments, monitoring, SLA, backup, and disaster recovery.
"""

from typing import Dict, Any, List, Optional

try:
    from .repository_manager import RepositoryManager
    from .git_manager import GitManager
    from .branch_manager import BranchManager
    from .merge_manager import MergeManager, MergeStrategy
    from .pull_request_manager import PullRequestManager
    from .code_review_manager import CodeReviewManager
    from .pipeline_manager import PipelineManager
    from .pipeline_executor import PipelineExecutor
    from .stage_manager import StageManager, PipelineStage
    from .artifact_registry import ArtifactRegistry
    from .package_registry import PackageRegistry
    from .environment_manager import DevOpsEnvironmentManager, DeploymentEnvironment
    from .deployment_manager import DeploymentManager, DeploymentStrategy
    from .release_pipeline import ReleasePipeline
    from .rollback_manager import RollbackManager
    from .infrastructure_manager import InfrastructureManager
    from .terraform_manager import TerraformManager
    from .kubernetes_manager import KubernetesManager
    from .docker_manager import DockerManager
    from .cloud_manager import CloudManager, CloudProvider
    from .secrets_bridge import SecretsBridge
    from .monitoring_manager import MonitoringManager
    from .observability_manager import ObservabilityManager
    from .incident_manager import IncidentManager, IncidentSeverity
    from .sla_manager import SLAManager
    from .backup_manager import BackupManager
    from .disaster_recovery import DisasterRecoveryManager
    from .devops_dashboard import DevOpsDashboard
except ImportError:
    from repository_manager import RepositoryManager
    from git_manager import GitManager
    from branch_manager import BranchManager
    from merge_manager import MergeManager, MergeStrategy
    from pull_request_manager import PullRequestManager
    from code_review_manager import CodeReviewManager
    from pipeline_manager import PipelineManager
    from pipeline_executor import PipelineExecutor
    from stage_manager import StageManager, PipelineStage
    from artifact_registry import ArtifactRegistry
    from package_registry import PackageRegistry
    from environment_manager import DevOpsEnvironmentManager, DeploymentEnvironment
    from deployment_manager import DeploymentManager, DeploymentStrategy
    from release_pipeline import ReleasePipeline
    from rollback_manager import RollbackManager
    from infrastructure_manager import InfrastructureManager
    from terraform_manager import TerraformManager
    from kubernetes_manager import KubernetesManager
    from docker_manager import DockerManager
    from cloud_manager import CloudManager, CloudProvider
    from secrets_bridge import SecretsBridge
    from monitoring_manager import MonitoringManager
    from observability_manager import ObservabilityManager
    from incident_manager import IncidentManager, IncidentSeverity
    from sla_manager import SLAManager
    from backup_manager import BackupManager
    from disaster_recovery import DisasterRecoveryManager
    from devops_dashboard import DevOpsDashboard


class DevOpsEngine:
    """
    Master Facade for Enterprise DevOps & Delivery Platform (v0.16.0).
    Unifies end-to-end SDLC automation from code commit to cloud production deployment.
    """

    def __init__(self):
        self.repository_manager = RepositoryManager()
        self.git_manager = GitManager()
        self.branch_manager = BranchManager()
        self.merge_manager = MergeManager()
        self.pull_request_manager = PullRequestManager()
        self.code_review_manager = CodeReviewManager()
        self.pipeline_manager = PipelineManager()
        self.pipeline_executor = PipelineExecutor()
        self.stage_manager = StageManager()
        self.artifact_registry = ArtifactRegistry()
        self.package_registry = PackageRegistry()
        self.environment_manager = DevOpsEnvironmentManager()
        self.deployment_manager = DeploymentManager()
        self.release_pipeline = ReleasePipeline()
        self.rollback_manager = RollbackManager()
        self.infrastructure_manager = InfrastructureManager()
        self.terraform_manager = TerraformManager()
        self.kubernetes_manager = KubernetesManager()
        self.docker_manager = DockerManager()
        self.cloud_manager = CloudManager()
        self.secrets_bridge = SecretsBridge()
        self.monitoring_manager = MonitoringManager()
        self.observability_manager = ObservabilityManager()
        self.incident_manager = IncidentManager()
        self.sla_manager = SLAManager()
        self.backup_manager = BackupManager()
        self.disaster_recovery = DisasterRecoveryManager()
        self.dashboard = DevOpsDashboard(
            pipeline_executor=self.pipeline_executor,
            deployment_manager=self.deployment_manager,
            sla_manager=self.sla_manager,
            incident_manager=self.incident_manager
        )

    def run_full_cicd_pipeline(
        self,
        app_name: str,
        version: str,
        target_env: DeploymentEnvironment = DeploymentEnvironment.STAGING
    ) -> Dict[str, Any]:
        """Executes full CI/CD pipeline from build to target environment deployment."""
        stages = self.stage_manager.get_default_stage_sequence()
        pipeline_res = self.pipeline_executor.execute_pipeline(
            pipeline_name=f"{app_name}_cicd",
            stages=stages[:5]  # Build through DeployStaging
        )

        deploy_res = self.deployment_manager.deploy(
            app_name=app_name,
            version=version,
            environment=target_env,
            strategy=DeploymentStrategy.ROLLING_UPDATE
        )

        return {
            "app_name": app_name,
            "version": version,
            "pipeline": pipeline_res,
            "deployment": deploy_res,
            "status": "SUCCESS"
        }

    def get_sdlc_status(self) -> Dict[str, Any]:
        """Returns SDLC overview metrics."""
        return self.dashboard.get_sdlc_overview()
