"""
Delivery Pipeline Adapter (v1.0.0)
Primary entry point for the Delivery Engine, integrating Product Intelligence Engine, Architecture Engine,
Software Council, Code Generation Engine, Verification Engine, and Release Management.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.delivery_engine.delivery_pipeline import DeliveryPipeline


class DeliveryPipelineAdapter:
    """
    Primary interface for executing autonomous software project delivery.
    """

    def __init__(self, pipeline: Optional[DeliveryPipeline] = None) -> None:
        self.pipeline = pipeline or DeliveryPipeline()

    def execute_full_delivery(
        self,
        idea_prompt: str,
        project_name: str = "DeliveryApp",
        security_level: str = "HIGH"
    ) -> Dict[str, Any]:
        """
        Executes end-to-end autonomous delivery pipeline.

        Returns:
            Dict containing delivery results and certified boolean.
        """
        return self.pipeline.execute_delivery(
            idea_prompt=idea_prompt,
            project_name=project_name,
            security_level=security_level
        )
