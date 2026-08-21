import time
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional
from .recommendation_engine import SystemRecommendation
from .benchmark_engine import BenchmarkReport

@dataclass
class EvolutionReport:
    improvements_made: List[str] = field(default_factory=list)
    detected_problems: List[str] = field(default_factory=list)
    performance_trends: Dict[str, float] = field(default_factory=dict)
    recommendations: List[SystemRecommendation] = field(default_factory=list)
    rollback_history: List[str] = field(default_factory=list)
    generated_at: float = field(default_factory=time.time)

class EvolutionReporter:
    """
    Generates evolution summary reports, trend analysis, and recommendation logs.
    """
    def generate_report(
        self,
        improvements: List[str],
        problems: List[str],
        recommendations: List[SystemRecommendation],
        benchmark: BenchmarkReport
    ) -> EvolutionReport:
        trends = {
            "overall_benchmark": benchmark.overall_benchmark,
            "accuracy": benchmark.accuracy_score,
            "speed": benchmark.speed_score,
            "security": benchmark.security_score
        }

        return EvolutionReport(
            improvements_made=improvements,
            detected_problems=problems,
            performance_trends=trends,
            recommendations=recommendations
        )
