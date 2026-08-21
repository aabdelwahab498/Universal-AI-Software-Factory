"""
Pipeline Adapter (v1.0.0)
Primary entry point for the Autonomous Global Pattern Mining Engine.
Integrates non-invasively across all factory components to execute pattern mining, correlation discovery,
trend forecasting, and publication.
"""

from __future__ import annotations
from typing import Dict, Any, Optional, List

from mobile_factory.global_pattern_engine.pattern_pipeline import PatternPipeline


class PatternPipelineAdapter:
    """
    Primary interface for executing pattern mining, correlation discovery, and report generation.
    """

    def __init__(self, pipeline: Optional[PatternPipeline] = None) -> None:
        self.pipeline = pipeline or PatternPipeline()

    def mine_and_certify_patterns(
        self,
        idea_prompt: str = "Enterprise multi-tenant platform",
        historical_projects: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        """
        Executes end-to-end global pattern mining pipeline and returns certified pattern results.

        Returns:
            Dict containing pattern report, markdown text, rankings, correlations, clusters, and publication results.
        """
        return self.pipeline.execute_pattern_mining(
            idea_prompt=idea_prompt,
            historical_projects=historical_projects
        )
