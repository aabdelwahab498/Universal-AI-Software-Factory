from enum import Enum
from dataclasses import dataclass
from typing import Dict, Any, List, Optional

class EvolutionStrategyType(str, Enum):
    SPEED_OPTIMIZED = "SPEED_OPTIMIZED"
    QUALITY_OPTIMIZED = "QUALITY_OPTIMIZED"
    COST_OPTIMIZED = "COST_OPTIMIZED"
    SECURITY_OPTIMIZED = "SECURITY_OPTIMIZED"
    BALANCED = "BALANCED"

@dataclass
class StrategyProfile:
    strategy_type: EvolutionStrategyType
    weights: Dict[str, float]
    description: str

class StrategyEngine:
    """
    Selects evolution strategy profiles based on project optimization goals.
    """
    def select_strategy(self, strategy_type: EvolutionStrategyType = EvolutionStrategyType.BALANCED) -> StrategyProfile:
        if strategy_type == EvolutionStrategyType.SPEED_OPTIMIZED:
            weights = {"speed": 0.5, "accuracy": 0.25, "cost": 0.15, "quality": 0.1}
            desc = "Prioritize execution latency reduction and parallel pipeline steps."
        elif strategy_type == EvolutionStrategyType.QUALITY_OPTIMIZED:
            weights = {"speed": 0.1, "accuracy": 0.4, "cost": 0.1, "quality": 0.4}
            desc = "Prioritize zero-bug code generation and multi-stage peer reviews."
        elif strategy_type == EvolutionStrategyType.SECURITY_OPTIMIZED:
            weights = {"speed": 0.1, "accuracy": 0.2, "cost": 0.1, "quality": 0.1, "security": 0.5}
            desc = "Enforce strict security policy checks and vulnerability scanning."
        else:
            weights = {"speed": 0.25, "accuracy": 0.25, "cost": 0.25, "quality": 0.25}
            desc = "Balanced trade-off between speed, cost, quality, and accuracy."

        return StrategyProfile(strategy_type=strategy_type, weights=weights, description=desc)
