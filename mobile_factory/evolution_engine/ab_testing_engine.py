"""
A/B Testing Engine (v1.0.0)
Executes concurrent A/B and multivariate experiments across strategies, prompts,
architectures, and code generators. Automatically selects winning variants.
"""

from __future__ import annotations
from typing import List, Dict, Any, Optional
from mobile_factory.evolution_engine.models import ABTestExperiment, ABTestResult, PromptCandidate
from mobile_factory.evolution_engine.prompt_evolution import PromptEvolution


class ABTestingEngine:
    """
    Orchestrates A/B experimentation across strategy options and prompts.
    """

    def __init__(self, prompt_evolution: Optional[PromptEvolution] = None) -> None:
        self.prompt_evolution = prompt_evolution or PromptEvolution()
        self.active_experiments: Dict[str, ABTestExperiment] = {}

    def run_experiment(self, target_engine: str, base_prompt: str) -> ABTestResult:
        """
        Runs an A/B test experiment and returns the winning result.
        """
        exp = self.prompt_evolution.create_prompt_experiment(target_engine, base_prompt)
        self.active_experiments[exp.experiment_id] = exp
        
        res = self.prompt_evolution.evaluate_experiment(exp)
        return res
