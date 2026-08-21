"""
Enterprise DevOps & Delivery Platform v0.16.0
Complete SDLC software delivery platform managing repository operations, git branching,
AI code reviews, CI/CD pipelines, Docker, Kubernetes, Terraform IaC, multi-cloud deployments,
monitoring, SLA tracking, backup, and disaster recovery.
"""

from .repository_manager import RepositoryManager
from .git_manager import GitManager
from .branch_manager import BranchManager
from .merge_manager import MergeManager
from .pull_request_manager import PullRequestManager, PullRequestStatus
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
from .devops_engine import DevOpsEngine

__version__ = "0.16.0"
