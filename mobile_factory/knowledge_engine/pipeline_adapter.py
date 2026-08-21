"""
Knowledge Pipeline Adapter (v1.0.0)
Primary entry point for the Knowledge Graph & Learning Engine.
Integrates non-invasively across Product Intelligence, Architecture Engine, Software Council,
Generation Engine, Verification Engine, Governance Engine, Business Intelligence, and Digital Twin.
"""

from __future__ import annotations
from typing import Dict, Any, Optional

from mobile_factory.knowledge_engine.knowledge_pipeline import KnowledgePipeline


class KnowledgePipelineAdapter:
    """
    Primary interface for executing knowledge queries, historical recommendations,
    and post-execution continuous learning updates.
    """

    def __init__(self, pipeline: Optional[KnowledgePipeline] = None) -> None:
        self.pipeline = pipeline or KnowledgePipeline()

    def process_and_certify_knowledge(
        self,
        idea_prompt: str,
        project_name: str = "KnowledgeApp",
        security_level: str = "HIGH",
        compliance_standard: str = "GDPR",
        target_concurrent_users: int = 10000,
        domain: str = "Enterprise"
    ) -> Dict[str, Any]:
        """
        Executes knowledge ingestion, graph updates, learning loops, and report generation.

        Returns:
            Dict containing project knowledge, graph summaries, recommendations, and markdown report.
        """
        return self.pipeline.process_and_learn(
            idea_prompt=idea_prompt,
            project_name=project_name,
            security_level=security_level,
            compliance_standard=compliance_standard,
            target_concurrent_users=target_concurrent_users,
            domain=domain
        )
