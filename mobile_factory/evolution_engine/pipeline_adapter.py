"""
Evolution Pipeline Adapter (v1.0.0)
Primary entry point for the Self-Evolving Engineering Intelligence Engine.
Integrates non-invasively across all factory subsystems to observe telemetry, trigger evolution cycles,
and certify autonomous self-improvement.
"""

from __future__ import annotations
from typing import Dict, Any, Optional

from mobile_factory.evolution_engine.evolution_pipeline import EvolutionPipeline


class EvolutionPipelineAdapter:
    """
    Primary interface for executing autonomous self-evolution cycles and generating reports.
    """

    def __init__(self, pipeline: Optional[EvolutionPipeline] = None) -> None:
        self.pipeline = pipeline or EvolutionPipeline()

    def execute_self_evolution(
        self,
        upstream_telemetry: Optional[Dict[str, Any]] = None,
        prompt_to_optimize: str = "Generate production ready code"
    ) -> Dict[str, Any]:
        """
        Executes end-to-end self-evolution cycle, A/B testing, and certification.

        Returns:
            Dict containing evolution report, markdown document, KPIs, and rollback records.
        """
        return self.pipeline.execute_evolution(
            upstream_telemetry=upstream_telemetry,
            prompt_to_optimize=prompt_to_optimize
        )
