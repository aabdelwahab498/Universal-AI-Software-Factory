"""
Business Pipeline Adapter (v1.0.0)
Primary entry point for the Business Intelligence Engine, integrating Product Intelligence,
Architecture, Software Council, Delivery, Governance, and Economic pipelines.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.business_intelligence.business_pipeline import BusinessIntelligencePipeline


class BusinessPipelineAdapter:
    """
    Primary interface for executing business intelligence, economic analysis, and investment decision certification.
    """

    def __init__(self, pipeline: Optional[BusinessIntelligencePipeline] = None) -> None:
        self.pipeline = pipeline or BusinessIntelligencePipeline()

    def analyze_and_certify(
        self,
        idea_prompt: str,
        project_name: str = "EconomicApp",
        security_level: str = "HIGH",
        unprofitable: bool = False
    ) -> Dict[str, Any]:
        """
        Executes end-to-end business intelligence evaluation and economic certification.

        Returns:
            Dict containing economic analysis results and certified boolean.
        """
        return self.pipeline.execute_business_analysis(
            idea_prompt=idea_prompt,
            project_name=project_name,
            security_level=security_level,
            unprofitable=unprofitable
        )
