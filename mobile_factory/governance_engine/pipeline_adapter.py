"""
Governance Pipeline Adapter (v1.0.0)
Primary entry point for the Governance Engine, integrating Product Intelligence, Architecture,
Software Council, Code Generation, Verification, Delivery, and Governance pipelines.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.governance_engine.governance_pipeline import GovernancePipeline


class GovernancePipelineAdapter:
    """
    Primary interface for executing enterprise software governance audits and certification.
    """

    def __init__(self, pipeline: Optional[GovernancePipeline] = None) -> None:
        self.pipeline = pipeline or GovernancePipeline()

    def audit_and_certify(
        self,
        idea_prompt: str,
        project_name: str = "EnterpriseApp",
        security_level: str = "HIGH",
        compliance_standard: str = "GDPR"
    ) -> Dict[str, Any]:
        """
        Executes end-to-end governance audit and certification pipeline.

        Returns:
            Dict containing governance results and certified boolean.
        """
        return self.pipeline.execute_governance(
            idea_prompt=idea_prompt,
            project_name=project_name,
            security_level=security_level,
            compliance_standard=compliance_standard
        )
