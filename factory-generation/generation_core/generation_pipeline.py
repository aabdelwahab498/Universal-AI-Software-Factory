"""
Generation Pipeline (v0.19.0)
DAG execution pipeline coordinating stage generators in autonomous sequence.
"""

from typing import Dict, Any, List, Optional
try:
    from .generation_context import GenerationContext
    from .generation_session import GenerationSession
    from .generation_state import GenerationState, GenerationStage
except ImportError:
    from generation_context import GenerationContext
    from generation_session import GenerationSession
    from generation_state import GenerationState, GenerationStage


class GenerationPipeline:
    """
    Coordinates end-to-end execution of generation stages.
    """

    def __init__(self, context: GenerationContext, session: Optional[GenerationSession] = None):
        self.context: GenerationContext = context
        self.session: GenerationSession = session or GenerationSession()
        self.state: GenerationState = GenerationState()

    def execute_stage(self, stage: GenerationStage, stage_func) -> Dict[str, Any]:
        """Executes a pipeline stage."""
        self.state.set_stage(stage)
        result = stage_func(self.context, self.session)
        return {"stage": stage.value, "status": "COMPLETED", "result": result}
