"""
Stage Manager (v0.16.0)
Manages stage transitions across Build, Test, SecurityScan, Package, DeployStaging,
ProdApproval, and DeployProd.
"""

from enum import Enum
from typing import Dict, Any, List, Optional


class PipelineStage(str, Enum):
    BUILD = "BUILD"
    TEST = "TEST"
    SECURITY_SCAN = "SECURITY_SCAN"
    PACKAGE = "PACKAGE"
    DEPLOY_STAGING = "DEPLOY_STAGING"
    PROD_APPROVAL = "PROD_APPROVAL"
    DEPLOY_PROD = "DEPLOY_PROD"


class StageManager:
    """
    Manages stage order and gating rules for pipeline executions.
    """

    DEFAULT_STAGES = [
        PipelineStage.BUILD,
        PipelineStage.TEST,
        PipelineStage.SECURITY_SCAN,
        PipelineStage.PACKAGE,
        PipelineStage.DEPLOY_STAGING,
        PipelineStage.PROD_APPROVAL,
        PipelineStage.DEPLOY_PROD
    ]

    def get_default_stage_sequence(self) -> List[str]:
        """Returns standard enterprise CI/CD stage list."""
        return [s.value for s in self.DEFAULT_STAGES]

    def validate_stage_transition(self, current_stage: PipelineStage, next_stage: PipelineStage) -> bool:
        """Validates if transition between stages is permitted."""
        curr_idx = self.DEFAULT_STAGES.index(current_stage)
        next_idx = self.DEFAULT_STAGES.index(next_stage)
        return next_idx == curr_idx + 1
