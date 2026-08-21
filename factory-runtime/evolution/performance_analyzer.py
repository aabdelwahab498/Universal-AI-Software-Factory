from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional

@dataclass
class PerformanceScore:
    accuracy: float  # 0.0 to 100.0
    speed: float     # 0.0 to 100.0
    cost: float      # 0.0 to 100.0 (100 = most cost efficient)
    quality: float   # 0.0 to 100.0
    overall_score: float

class PerformanceAnalyzer:
    """
    Evaluates historical metrics across agents, workflows, and AI provider drivers.
    """
    def analyze_agent_performance(
        self,
        agent_id: str,
        success_count: int,
        failure_count: int,
        avg_execution_ms: float,
        token_usage: int
    ) -> PerformanceScore:
        total = success_count + failure_count or 1
        accuracy = round((success_count / total) * 100.0, 2)

        # Speed score heuristic (under 2000ms = 100)
        speed = max(0.0, round(100.0 - max(0.0, (avg_execution_ms - 2000) / 100.0), 2))

        # Cost efficiency heuristic (under 1000 tokens = 100)
        cost = max(0.0, round(100.0 - max(0.0, (token_usage - 1000) / 50.0), 2))

        quality = round((accuracy * 0.6) + (speed * 0.2) + (cost * 0.2), 2)
        overall = round((accuracy * 0.4) + (speed * 0.2) + (cost * 0.2) + (quality * 0.2), 2)

        return PerformanceScore(
            accuracy=accuracy,
            speed=speed,
            cost=cost,
            quality=quality,
            overall_score=overall
        )
