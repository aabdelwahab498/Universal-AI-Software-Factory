"""
Generation State (v0.19.0)
Generation stage definitions and execution state machine tracker.
"""

from enum import Enum
from typing import Dict, Any, List, Optional


class GenerationStage(str, Enum):
    INIT = "INIT"
    PLANNING = "PLANNING"
    ARCHITECTING = "ARCHITECTING"
    DATABASE = "DATABASE"
    BACKEND = "BACKEND"
    FRONTEND = "FRONTEND"
    AI_SERVICES = "AI_SERVICES"
    INFRASTRUCTURE = "INFRASTRUCTURE"
    TESTS = "TESTS"
    DOCUMENTATION = "DOCUMENTATION"
    VALIDATING = "VALIDATING"
    COMPLETED = "COMPLETED"


class GenerationState:
    """
    State tracking machine for generation stage progression.
    """

    def __init__(self):
        self.current_stage: GenerationStage = GenerationStage.INIT
        self.history: List[Dict[str, Any]] = []

    def set_stage(self, stage: GenerationStage):
        """Updates current generation stage."""
        self.current_stage = stage
        self.history.append({"stage": stage.value, "timestamp": 12345.6})
