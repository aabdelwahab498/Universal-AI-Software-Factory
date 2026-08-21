"""
Council Pipeline Adapter (v1.0.0)
Integrates Architecture Engine -> Software Council -> Code Generation Engine -> Verification Engine.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.architecture_engine import RequirementSpec
from mobile_factory.software_council.council_pipeline import SoftwareCouncilPipeline


class CouncilPipelineAdapter:
    """
    Primary interface for orchestrating multi-agent software engineering council pipeline.
    """

    def __init__(self, pipeline: Optional[SoftwareCouncilPipeline] = None) -> None:
        self.pipeline = pipeline or SoftwareCouncilPipeline()

    def process_requirements(
        self,
        system_name: str,
        domain_type: str,
        description: str,
        security_level: str = "HIGH"
    ) -> Dict[str, Any]:
        """
        Processes project requirements through the multi-agent council pipeline.

        Returns:
            Dict containing council pipeline execution results.
        """
        spec = RequirementSpec(
            system_name=system_name,
            domain_type=domain_type,
            description=description,
            security_level=security_level
        )
        return self.pipeline.execute_council_pipeline(spec)
